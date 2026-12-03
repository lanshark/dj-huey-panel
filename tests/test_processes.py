import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_python(code, env):
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def test_separate_consumers_record_history_for_both_queues(tmp_path):
    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "tests.process_settings",
        "HUEY_PANEL_TEST_DIR": str(tmp_path),
        "PYTHONPATH": str(ROOT / "example_project") + os.pathsep + str(ROOT),
    }
    subprocess.run(
        [sys.executable, "-m", "django", "migrate", "--noinput"],
        cwd=ROOT,
        env=env,
        check=True,
        capture_output=True,
        timeout=20,
    )
    ids = json.loads(
        run_python(
            """
import django, json
django.setup()
from tests.processapp.tasks import add, email
print(json.dumps([add(2, 3).id, email("hello").id]))
""",
            env,
        )
    )
    consumers = []
    logs = []
    try:
        for name in ("default", "emails"):
            log = open(tmp_path / f"{name}.log", "w+")
            logs.append(log)
            consumers.append(
                subprocess.Popen(
                    [sys.executable, "-m", "django", "djangohuey", "--queue", name],
                    cwd=ROOT,
                    env=env,
                    stdout=log,
                    stderr=log,
                )
            )
        # Read the database directly to observe cross-process writes, without
        # sharing Django's in-process test database or queue objects.
        import sqlite3

        deadline = time.monotonic() + 15
        records = []
        while time.monotonic() < deadline:
            with sqlite3.connect(tmp_path / "django.db") as connection:
                records = connection.execute(
                    "SELECT queue, task_id, status, result, attempt_count "
                    "FROM dj_huey_panel_history_taskrecord ORDER BY queue"
                ).fetchall()
            if len(records) == 2 and all(row[2] == "SUCCESS" for row in records):
                break
            if any(process.poll() is not None for process in consumers):
                break
            time.sleep(0.1)
        for log in logs:
            log.flush()
            log.seek(0)
        assert records == [
            ("default", ids[0], "SUCCESS", "5", 1),
            ("emails", ids[1], "SUCCESS", "'HELLO'", 1),
        ], [log.read() for log in logs]
        # Inspect from a fresh application process, then read both results.
        assert json.loads(
            run_python(
                f"""
import django, json
django.setup()
from dj_huey_panel.backends import get_backend
from dj_huey_panel.queues import get_queue
from django.contrib.auth import get_user_model
from django.test import Client
ids = {ids!r}
get_backend("default").get_task_detail(ids[0])
get_backend("emails").get_task_detail(ids[1])
user = get_user_model().objects.create_user("smoke-staff", is_staff=True)
client = Client()
client.force_login(user)
for page in ("", "tasks/", "queues/", "queues/emails/", "periodic/", "workers/", "configuration/"):
    response = client.get("/admin/dj-huey-panel/" + page, {{"queue": "emails"}})
    assert response.status_code == 200, (page, response.status_code)
assert client.get("/tasks/").status_code == 200
response = client.post("/tasks/launch/", {{"task_type": "quick"}})
assert response.status_code == 200 and response.json()["queue"] == "default"
print(json.dumps([get_queue("default").result(ids[0]), get_queue("emails").result(ids[1])]))
""",
                env,
            )
        ) == [5, "HELLO"]
    finally:
        for process in consumers:
            if process.poll() is None:
                process.send_signal(signal.SIGINT)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        for log in logs:
            log.close()


def test_native_integration_without_history_tables(tmp_path):
    env = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "tests.native_settings",
        "HUEY_PANEL_TEST_DIR": str(tmp_path),
    }
    output = run_python(
        """
import django
django.setup()
from huey.contrib.djhuey import HUEY, task
from dj_huey_panel.backends import get_backend
from dj_huey_panel.queues import get_queue, queue_names
@task()
def add(a, b):
    return a + b
result = add(3, 4)
assert queue_names() == ["default"] and get_queue() is HUEY
backend = get_backend("default")
assert backend.summary()["pending"] == 1
assert backend.get_tasks().page.object_list[0]["id"] == result.id
HUEY.execute(HUEY.dequeue())
assert backend.get_task_detail(result.id)[0]["result"] == "7"
assert result.get() == 7
print("ok")
""",
        env,
    )
    assert output == "ok"
    assert not (tmp_path / "django.db").exists()
