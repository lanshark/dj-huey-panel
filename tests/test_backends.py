from unittest.mock import patch

import pytest
from huey import crontab

from dj_huey_panel.backends import HueyBackend
from dj_huey_panel.queues import get_queue

pytestmark = pytest.mark.django_db


def test_queue_reads_do_not_dequeue_or_consume_results(huey, settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}

    @huey.task()
    def add(a, b):
        return a + b

    result = add(1, 2)
    backend = HueyBackend("default", huey)
    assert backend.get_tasks().page.object_list[0]["id"] == result.id
    assert backend.get_task_detail(result.id)[0]["args"] == "(1, 2)"
    assert huey.pending_count() == 1
    huey.execute(huey.dequeue())
    for _ in range(2):
        assert backend.get_task_detail(result.id)[0]["result"] == "3"
    assert result.get() == 3


def test_failure_result_reads_preserve_application_error(huey, settings):
    from huey.exceptions import TaskException

    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}

    @huey.task()
    def fail():
        raise ValueError("expected failure")

    result = fail()
    huey.execute(huey.dequeue())
    task, error = HueyBackend("default", huey).get_task_detail(result.id)
    assert task["status"] == "UNKNOWN"
    assert "may still be running or retrying" in task["status_note"]
    assert not error
    with pytest.raises(TaskException):
        result.get()


def test_error_result_does_not_mark_assigned_retry_as_failed(huey, settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}
    calls = []

    @huey.task(retries=1)
    def retry_once():
        calls.append(True)
        if len(calls) == 1:
            raise ValueError("first attempt failed")
        return "done"

    result = retry_once()
    huey.execute(huey.dequeue())
    assigned_retry = huey.dequeue()
    backend = HueyBackend("default", huey)
    task, error = backend.get_task_detail(result.id)
    assert assigned_retry.id == result.id
    assert task["status"] == "UNKNOWN" and not error
    assert "first attempt failed" in task["error"]
    huey.execute(assigned_retry)
    assert backend.get_task_detail(result.id)[0]["status"] == "SUCCESS"
    assert result.get() == "done"


@pytest.mark.parametrize("value", [None, False, 0, ""])
def test_falsey_results_are_distinguished_from_missing_results(huey, settings, value):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}
    huey.put_result("known", value)
    backend = HueyBackend("default", huey)
    task, error = backend.get_task_detail("known")
    assert task["status"] == "SUCCESS" and task["result"] == repr(value)
    assert not error
    assert backend.get_task_detail("missing")[0] is None


def test_scheduled_snapshot_is_read_only_and_distinct_from_periodic(huey):
    @huey.task()
    def later():
        return "later"

    @huey.periodic_task(crontab(minute="*/5"))
    def periodic():
        return "periodic"

    result = later.schedule(delay=60)
    huey.execute(huey.dequeue())
    backend = HueyBackend("default", huey)
    assert backend.summary()["scheduled"] == 1
    assert backend.get_tasks("scheduled").page.object_list[0]["id"] == result.id
    assert huey.scheduled_count() == 1
    assert [row["name"] for row in backend.periodic_tasks()] == ["tests.test_backends.periodic"]


def test_snapshot_limit_is_explicit_and_bounds_reads(huey, settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False, "INSPECTION_LIMIT": 2}

    @huey.task()
    def noop():
        pass

    for _ in range(4):
        noop()
    with patch.object(huey, "pending", wraps=huey.pending) as pending:
        result = HueyBackend("default", huey).get_tasks()
    pending.assert_called_once_with(limit=3)
    assert result.truncated
    assert result.page.paginator.count == 2
    assert huey.pending_count() == 4


def test_queues_are_isolated_even_with_same_task_id(settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}
    first, second = get_queue("default"), get_queue("emails")
    first.put_result("shared", "first")
    second.put_result("shared", "second")
    assert HueyBackend("default", first).get_task_detail("shared")[0]["result"] == "'first'"
    assert HueyBackend("emails", second).get_task_detail("shared")[0]["result"] == "'second'"


def test_queue_failure_is_visible_without_leaking_credentials(huey):
    with patch.object(huey, "pending_count", side_effect=OSError("redis://user:secret@host")):
        result = HueyBackend("default", huey).summary()
    assert result["pending"] is None
    assert result["error"]
    assert "secret" not in result["error"]


def test_history_database_failure_is_reported(huey):
    from django.db import OperationalError

    backend = HueyBackend("default", huey)
    with patch.object(backend, "_history_tasks", side_effect=OperationalError("db down")):
        result = backend.get_tasks("history")
    assert result.error and not result.page.object_list
    with patch.object(backend, "_history_detail", side_effect=OperationalError("db down")):
        task, error = backend.get_task_detail("unknown")
    assert task is None and error


def test_history_search_status_and_pagination_are_queue_scoped(huey):
    from dj_huey_panel.history.models import TaskRecord

    for i in range(52):
        TaskRecord.objects.create(queue="default", task_id=str(i), name="matching", status="SUCCESS")
    TaskRecord.objects.create(queue="emails", task_id="hidden", name="matching", status="SUCCESS")
    TaskRecord.objects.create(queue="default", task_id="failed", name="matching", status="FAILURE")
    result = HueyBackend("default", huey).get_tasks("history", "matching", 2, "SUCCESS")
    assert result.page.paginator.count == 52
    assert len(result.page.object_list) == 2
    assert all(task["status"] == "SUCCESS" for task in result.page)


def test_history_lists_load_metadata_with_constant_query_count(huey, django_assert_num_queries):
    from dj_huey_panel.history.models import TaskRecord

    TaskRecord.objects.bulk_create(
        [
            TaskRecord(
                queue="default",
                task_id=str(i),
                name="large.task",
                status="SUCCESS",
                args="x" * 4000,
                result="x" * 4000,
                traceback="x" * 4000,
            )
            for i in range(60)
        ]
    )
    with django_assert_num_queries(2):
        result = HueyBackend("default", huey).get_tasks("history")
        assert len(result.page.object_list) == 50
        assert result.page.paginator.count == 60
    assert all("args" not in row and "result" not in row and "traceback" not in row for row in result.page.object_list)
    assert all(row["id"] == row["task_id"] for row in result.page.object_list)


@pytest.mark.parametrize("page", ["invalid", 0, -1, 999])
def test_invalid_pages_are_normalized(huey, page):
    assert HueyBackend("default", huey).get_tasks(page=page).page.number == 1
