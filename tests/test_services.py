"""Real service checks; opt in with --run-service-tests and explicit endpoints."""

import json
import os
import signal
import subprocess
import sys
import time
from contextlib import ExitStack
from datetime import datetime, timedelta
from datetime import timezone as dt_timezone
from uuid import uuid4

import pytest
from huey import PriorityRedisHuey, RedisHuey

from dj_huey_panel.backends import HueyBackend

from .test_processes import ROOT, run_python

pytestmark = pytest.mark.integration


def required_endpoint(name):
    value = os.environ.get(name)
    if not value:
        pytest.fail(f"Set {name} to an isolated test service before using --run-service-tests")
    return value


@pytest.fixture(params=[RedisHuey, PriorityRedisHuey], ids=["redis", "priority-redis"])
def redis_queue(request, settings):
    from redis import ConnectionPool

    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}
    queue = request.param(
        f"huey_panel_tests_{uuid4().hex}",
        connection_pool=ConnectionPool.from_url(
            required_endpoint("HUEY_PANEL_TEST_REDIS_URL"), socket_connect_timeout=2, socket_timeout=5
        ),
        read_timeout=1,
    )
    try:
        yield queue
    finally:
        # Huey.flush() deletes this unique queue's keys, never the Redis DB.
        queue.flush()


def test_redis_snapshots_scheduling_and_preserved_results(redis_queue):
    @redis_queue.task()
    def add(a, b):
        return a + b

    backend = HueyBackend("service", redis_queue)
    immediate = add(1, 2)
    assert backend.get_tasks().page.object_list[0]["id"] == immediate.id
    assert backend.summary()["pending"] == 1
    redis_queue.execute(redis_queue.dequeue())
    for _ in range(2):
        assert backend.get_task_detail(immediate.id)[0]["result"] == "3"
    assert immediate.get() == 3

    scheduled = add.schedule(args=(4, 5), delay=60)
    redis_queue.execute(redis_queue.dequeue())
    assert backend.get_tasks("scheduled").page.object_list[0]["id"] == scheduled.id
    assert backend.summary()["scheduled"] == 1
    assert redis_queue.scheduled_count() == 1
    due = datetime.now(dt_timezone.utc).replace(tzinfo=None) + timedelta(seconds=120)
    for task in redis_queue.read_schedule(due):
        redis_queue.enqueue(task)
    redis_queue.execute(redis_queue.dequeue(), timestamp=due)
    assert backend.get_task_detail(scheduled.id)[0]["result"] == "9"
    assert scheduled.get() == 9
    assert backend.summary()["scheduled"] == 0

    redis_queue.put_result("none-result", None)
    assert backend.get_task_detail("none-result")[0]["result"] == "None"


def test_redis_retry_error_is_not_a_terminal_failure(redis_queue):
    calls = []

    @redis_queue.task(retries=1)
    def retry_once():
        calls.append(True)
        if len(calls) == 1:
            raise ValueError("retry this task")
        return "done"

    backend = HueyBackend("service", redis_queue)
    result = retry_once()
    redis_queue.execute(redis_queue.dequeue())
    assert backend.get_task_detail(result.id)[0]["status"] == "PENDING"
    assigned_retry = redis_queue.dequeue()
    task, error = backend.get_task_detail(result.id)
    assert task["status"] == "UNKNOWN" and not error
    assert "retry this task" in task["error"]
    redis_queue.execute(assigned_retry)
    assert backend.get_task_detail(result.id)[0]["status"] == "SUCCESS"
    assert result.get() == "done"


def test_recording_failure_is_visible_across_processes_without_history_database(redis_queue, settings):
    from dj_huey_panel.history.health import HEALTH_KEY, read_recording_health

    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "tests.settings",
        "HUEY_PANEL_TEST_QUEUE_NAME": redis_queue.name,
        "HUEY_PANEL_TEST_QUEUE_CLASS": type(redis_queue).__name__,
        "PYTHONPATH": str(ROOT),
    }
    task_id = run_python(
        """
import django, os
django.setup()
import huey
from redis import ConnectionPool
from dj_huey_panel.history.tracking import register_tracker
queue = getattr(huey, os.environ["HUEY_PANEL_TEST_QUEUE_CLASS"])(
    os.environ["HUEY_PANEL_TEST_QUEUE_NAME"], connection_pool=ConnectionPool.from_url(
        os.environ["HUEY_PANEL_TEST_REDIS_URL"], socket_connect_timeout=2, socket_timeout=5), read_timeout=1)
register_tracker("service", queue)
@queue.task()
def echo():
    return "private-result"
# No migrations are run: this process has no history database tables.
result = echo()
queue.execute(queue.dequeue())
print(result.id)
""",
        env,
    )
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": True}
    assert read_recording_health(redis_queue)["status"] == "failure"
    assert read_recording_health(redis_queue)["error_type"] == "OperationalError"
    assert "private-result" not in repr(redis_queue.get(HEALTH_KEY, peek=True))
    assert redis_queue.result(task_id) == "private-result"


@pytest.fixture
def isolated_service_database():
    import psycopg
    from psycopg import sql
    from psycopg.conninfo import make_conninfo

    admin_dsn = required_endpoint("HUEY_PANEL_TEST_POSTGRES_DSN")
    database = f"huey_panel_tests_{uuid4().hex}"
    with psycopg.connect(admin_dsn, autocommit=True) as connection:
        connection.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database)))
    try:
        yield make_conninfo(admin_dsn, dbname=database), database
    finally:
        with psycopg.connect(admin_dsn, autocommit=True) as connection:
            connection.execute(sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(database)))


def test_redis_consumers_preserve_postgres_history_under_concurrency(tmp_path, isolated_service_database):
    import psycopg

    dsn, namespace = isolated_service_database
    redis_url = required_endpoint("HUEY_PANEL_TEST_REDIS_URL")
    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "tests.service_settings",
        "HUEY_PANEL_TEST_DATABASE_DSN": dsn,
        "HUEY_PANEL_TEST_NAMESPACE": namespace,
        "HUEY_PANEL_TEST_DIR": str(tmp_path),
        "HUEY_PANEL_TEST_REDIS_URL": redis_url,
        "PYTHONPATH": str(ROOT / "example_project") + os.pathsep + str(ROOT),
    }
    run_python(
        "import django; django.setup(); from django.core.management import call_command; "
        "call_command('migrate', verbosity=0)",
        env,
    )
    ids = json.loads(
        run_python(
            """
import django, json
django.setup()
from tests.processapp.tasks import delayed_add, delayed_email, retry_once
ids = [delayed_add(i, 1).id for i in range(12)]
ids += [delayed_email(str(i)).id for i in range(12)]
ids.append(retry_once("retried").id)
print(json.dumps(ids))
""",
            env,
        )
    )
    consumers = []
    try:
        with ExitStack() as stack:
            logs = [stack.enter_context((tmp_path / f"{name}.log").open("w+")) for name in ("default", "emails")]
            for name, log in zip(("default", "emails"), logs):
                consumers.append(
                    subprocess.Popen(
                        [sys.executable, "-m", "django", "djangohuey", "--queue", name],
                        cwd=ROOT,
                        env=env,
                        stdout=log,
                        stderr=log,
                    )
                )
            deadline = time.monotonic() + 20
            with psycopg.connect(dsn, autocommit=True) as connection:
                completed = 0
                while time.monotonic() < deadline:
                    completed = connection.execute(
                        "SELECT count(*) FROM dj_huey_panel_history_taskrecord WHERE status = 'SUCCESS'"
                    ).fetchone()[0]
                    if completed == len(ids) or any(process.poll() is not None for process in consumers):
                        break
                    time.sleep(0.1)
                for log in logs:
                    log.seek(0)
                assert completed == len(ids), [log.read() for log in logs]
                assert (
                    connection.execute("SELECT count(*) FROM dj_huey_panel_history_taskattempt").fetchone()[0]
                    == len(ids) + 1
                )
                assert connection.execute(
                    "SELECT number, status FROM dj_huey_panel_history_taskattempt "
                    "WHERE record_id = (SELECT id FROM dj_huey_panel_history_taskrecord WHERE task_id = %s) "
                    "ORDER BY number",
                    (ids[-1],),
                ).fetchall() == [(1, "FAILURE"), (2, "SUCCESS")]
                assert connection.execute(
                    "SELECT EXISTS (SELECT 1 FROM dj_huey_panel_history_taskattempt a "
                    "JOIN dj_huey_panel_history_taskattempt b ON a.record_id <> b.record_id "
                    "AND a.date_started < b.date_done AND b.date_started < a.date_done)"
                ).fetchone()[0], "The test must exercise overlapping executions"
            assert json.loads(
                run_python(
                    f"""
import django, json
django.setup()
from dj_huey_panel.backends import get_backend
from dj_huey_panel.queues import get_queue
ids = {ids!r}
for alias, task_id in (("default", ids[0]), ("emails", ids[12]), ("default", ids[-1])):
    task, error = get_backend(alias).get_task_detail(task_id)
    assert task["status"] == "SUCCESS" and not error
assert get_backend("default").get_tasks("history").page.paginator.count == 13
assert get_backend("emails").get_tasks("history").page.paginator.count == 12
print(json.dumps([get_queue("default").result(ids[0]),
                  get_queue("emails").result(ids[12]),
                  get_queue("default").result(ids[-1])]))
""",
                    env,
                )
            ) == [1, "0", "retried"]
    finally:
        for process in consumers:
            if process.poll() is None:
                process.send_signal(signal.SIGINT)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        for name in ("default", "emails"):
            RedisHuey(f"{namespace}_{name}", url=redis_url).flush()


def test_postgres_cleanup_keeps_a_task_that_resumes_while_waiting_for_its_lock(tmp_path, isolated_service_database):
    import psycopg

    dsn, namespace = isolated_service_database
    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "tests.service_settings",
        "HUEY_PANEL_TEST_DATABASE_DSN": dsn,
        "HUEY_PANEL_TEST_NAMESPACE": namespace,
        "HUEY_PANEL_TEST_DIR": str(tmp_path),
        "HUEY_PANEL_TEST_REDIS_URL": required_endpoint("HUEY_PANEL_TEST_REDIS_URL"),
        "PYTHONPATH": str(ROOT / "example_project") + os.pathsep + str(ROOT),
    }
    record_id = int(
        run_python(
            """
import django
django.setup()
from datetime import timedelta
from django.core.management import call_command
from django.utils import timezone
from dj_huey_panel.history.models import TaskRecord
call_command("migrate", verbosity=0)
record = TaskRecord.objects.create(queue="default", task_id="resumed", name="task",
    status="SUCCESS", date_done=timezone.now() - timedelta(days=10))
print(record.pk)
""",
            env,
        )
    )
    with psycopg.connect(dsn) as blocker, psycopg.connect(dsn, autocommit=True) as observer:
        blocker.execute("SELECT id FROM dj_huey_panel_history_taskrecord WHERE id = %s FOR UPDATE", (record_id,))
        process = subprocess.Popen(
            [sys.executable, "-m", "django", "purge_huey_history", "--days", "7", "--batch-size", "1"],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            deadline = time.monotonic() + 15
            waiting = False
            while time.monotonic() < deadline and process.poll() is None:
                waiting = observer.execute(
                    "SELECT EXISTS (SELECT 1 FROM pg_stat_activity WHERE datname = current_database() "
                    "AND wait_event_type = 'Lock' AND query LIKE '%%FOR UPDATE%%')"
                ).fetchone()[0]
                if waiting:
                    break
                time.sleep(0.1)
            assert waiting, "Cleanup must wait for the consumer's row lock"
            blocker.execute(
                "UPDATE dj_huey_panel_history_taskrecord SET status = 'STARTED', date_done = NULL WHERE id = %s",
                (record_id,),
            )
            blocker.commit()
            output, error = process.communicate(timeout=15)
            assert process.returncode == 0, error
            assert "Deleted 0 task records." in output
            assert observer.execute(
                "SELECT status, date_done FROM dj_huey_panel_history_taskrecord WHERE id = %s", (record_id,)
            ).fetchone() == ("STARTED", None)
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate(timeout=5)
