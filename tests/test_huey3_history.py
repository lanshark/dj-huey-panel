"""Regression checks for the events introduced by Huey 3."""

from datetime import datetime, timedelta, timezone
from io import StringIO
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.db import OperationalError
from django.utils import timezone as django_timezone
from huey import Huey
from huey import exceptions as huey_exceptions
from huey.constants import EmptyData
from huey.exceptions import TaskException

from dj_huey_panel.backends import HueyBackend
from dj_huey_panel.history import tracking
from dj_huey_panel.history.health import read_recording_health
from dj_huey_panel.history.models import TaskRecord

pytestmark = [
    pytest.mark.django_db,
    pytest.mark.skipif(
        not all(hasattr(huey_exceptions, name) for name in ("TaskTimeout", "RateLimitExceeded")),
        reason="Requires Huey 3 timeout and rate-limit APIs",
    ),
]
OUTCOMES = [("timeout", "TIMEOUT"), ("rate-limited", "RATE_LIMITED")]


def _fail_once(huey: Huey, operation: str, retries: int = 0, force_retry: bool = False):
    calls = 0

    @huey.task(retries=retries)
    def task():
        nonlocal calls
        calls += 1
        if calls == 1:
            if operation == "timeout":
                raise huey_exceptions.TaskTimeout("private-token")
            raise huey_exceptions.RateLimitExceeded("private-token", 0, retry=force_retry)
        return "done"

    return task


def _execute_retry(huey: Huey) -> None:
    due = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(seconds=2)
    for task in huey.read_schedule(due):
        huey.enqueue(task)
    huey.execute(huey.dequeue(), timestamp=due)


@pytest.mark.parametrize(("operation", "expected"), OUTCOMES)
@pytest.mark.parametrize("retries", [0, 1])
@pytest.mark.parametrize("results", [False, True])
def test_outcomes_close_history_and_preserve_retry_semantics(
    huey: Huey, monkeypatch: pytest.MonkeyPatch, operation: str, expected: str, retries: int, results: bool
) -> None:
    """Specific attempt outcomes survive retrying without consuming results."""
    monkeypatch.setattr(huey, "results", results)
    task = _fail_once(huey, operation, retries).s()
    huey.enqueue(task)
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(queue="default", task_id=task.id)
    attempt = record.attempts.get()
    assert attempt.status == expected and attempt.date_done >= attempt.date_started
    assert record.status == ("RETRY" if retries else expected)
    assert (record.date_done is None) == bool(retries)
    backend = HueyBackend("default", huey)
    assert backend.get_task_detail(task.id)[0]["status"] == record.status
    assert backend.get_tasks("history", status=record.status).page.paginator.count == 1

    if retries:
        assert huey.pending_count() + huey.scheduled_count() == 1
        _execute_retry(huey)
        record.refresh_from_db()
        assert record.status == "SUCCESS" and record.date_done >= record.date_started
        assert record.attempt_count == 2 and not record.error
        assert list(record.attempts.order_by("number").values_list("status", flat=True)) == [expected, "SUCCESS"]
        if results:
            assert huey.result(task.id, preserve=True) == "done"
            assert huey.result(task.id) == "done"
    elif results:
        with pytest.raises(TaskException, match="private-token"):
            huey.result(task.id)
    if not results:
        assert huey.get_raw(task.id, peek=True) is EmptyData


def test_rate_limit_can_force_a_retry_without_configured_retries(huey: Huey) -> None:
    """RateLimitExceeded(retry=True) retries even when the task declares none."""
    task = _fail_once(huey, "rate-limited", force_retry=True).s()
    huey.enqueue(task)
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(queue="default", task_id=task.id)
    assert record.status == "RETRY" and record.date_done is None
    assert record.attempts.get().status == "RATE_LIMITED"
    _execute_retry(huey)
    record.refresh_from_db()
    assert record.status == "SUCCESS" and record.attempt_count == 2
    assert huey.result(task.id) == "done"


@pytest.mark.parametrize(("operation", "expected"), OUTCOMES)
def test_terminal_outcomes_are_eligible_for_retention(huey: Huey, operation: str, expected: str) -> None:
    """Cleanup removes completed outcomes, retains live rows, and keeps results."""
    task = _fail_once(huey, operation).s()
    huey.enqueue(task)
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(queue="default", task_id=task.id)
    assert record.status == expected and record.date_done is not None
    record.date_done = django_timezone.now() - timedelta(days=10)
    record.save(update_fields=("date_done",))
    live = TaskRecord.objects.create(queue="default", task_id="retrying", status="RETRY")
    call_command("purge_huey_history", days=7, batch_size=1, stdout=StringIO())
    assert not TaskRecord.objects.filter(pk=record.pk).exists()
    assert TaskRecord.objects.filter(pk=live.pk).exists()
    with pytest.raises(TaskException, match="private-token"):
        huey.result(task.id)


@pytest.mark.parametrize(("operation", "expected"), OUTCOMES)
def test_error_summaries_obey_redaction_without_payload_storage(
    huey: Huey, settings, operation: str, expected: str
) -> None:
    """New outcomes retain redacted errors while application errors stay intact."""

    def redact(text: str, *, field: str, queue: str, task_name: str) -> str:
        return text.replace("private-token", "[filtered]")

    settings.DJ_HUEY_PANEL_SETTINGS = {
        "TRACK_TASKS": True,
        "HISTORY_STORE_PAYLOADS": False,
        "REDACT_TASK_DATA": redact,
    }
    task = _fail_once(huey, operation).s()
    huey.enqueue(task)
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(queue="default", task_id=task.id)
    assert record.status == expected
    assert record.args == record.kwargs == record.result == record.traceback == ""
    assert "[filtered]" in record.error and "private-token" not in record.error
    assert record.attempts.get().error == record.error
    with pytest.raises(TaskException, match="private-token"):
        huey.result(task.id)


@pytest.mark.parametrize(("operation", "expected"), OUTCOMES)
def test_tracking_failure_reports_new_operation_without_breaking_task(
    huey: Huey, operation: str, expected: str
) -> None:
    """A failed event write publishes metadata without interrupting execution."""
    original = tracking.store_signal

    def record_or_fail(name, queue, signal, task, exc=None):
        if signal == operation:
            raise OperationalError("private database detail")
        return original(name, queue, signal, task, exc)

    task = _fail_once(huey, operation).s()
    with patch.object(tracking, "store_signal", side_effect=record_or_fail):
        huey.enqueue(task)
        huey.execute(huey.dequeue())
    health = read_recording_health(huey)
    assert health["status"] == "failure" and health["operation"] == operation
    assert health["error_type"] == "OperationalError" and "private database detail" not in repr(health)
    assert TaskRecord.objects.get(queue="default", task_id=task.id).attempts.get().status == expected
    with pytest.raises(TaskException, match="private-token"):
        huey.result(task.id)
