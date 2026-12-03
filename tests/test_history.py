from datetime import datetime, timedelta
from datetime import timezone as dt_timezone
from io import StringIO
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.utils import timezone
from huey import MemoryHuey
from huey.exceptions import CancelExecution, RetryTask

from dj_huey_panel.history.models import TaskRecord
from dj_huey_panel.history.tracking import register_tracker

pytestmark = pytest.mark.django_db


def test_success_records_attempt_and_result_without_consuming_it(huey):
    @huey.task()
    def add(a, b):
        return a + b

    result = add(1, 2)
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert record.status == "SUCCESS"
    assert record.result == "3"
    assert record.attempt_count == 1
    assert record.date_done >= record.date_started
    attempt = record.attempts.get()
    assert attempt.number == 1 and attempt.status == "SUCCESS"
    assert result.get() == 3


def test_retry_keeps_failed_attempt_then_completes(huey):
    calls = []

    @huey.task(retries=1, retry_delay=1)
    def flaky():
        calls.append(True)
        if len(calls) == 1:
            raise ValueError("try again")
        return "done"

    result = flaky()
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert record.status == "RETRY"
    assert record.date_done is None
    assert record.attempts.get().status == "FAILURE"
    due = datetime.now(dt_timezone.utc).replace(tzinfo=None) + timedelta(seconds=5)
    for task in huey.read_schedule(due):
        huey.enqueue(task)
    huey.execute(huey.dequeue(), timestamp=due)
    record.refresh_from_db()
    assert record.status == "SUCCESS"
    assert record.attempt_count == 2
    assert record.error == ""
    assert list(record.attempts.order_by("number").values_list("status", flat=True)) == [
        "FAILURE",
        "SUCCESS",
    ]


def test_retry_task_exception_and_terminal_failure(huey):
    calls = []

    @huey.task()
    def retry_once():
        calls.append(True)
        if len(calls) == 1:
            raise RetryTask()
        raise ValueError("finished failing")

    result = retry_once()
    huey.execute(huey.dequeue())
    assert TaskRecord.objects.get(task_id=result.id).status == "RETRY"
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert record.status == "FAILURE" and record.date_done
    assert record.attempt_count == 2


def test_payload_persistence_can_be_disabled_and_values_are_bounded(huey, settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": True, "HISTORY_STORE_PAYLOADS": False}

    @huey.task()
    def echo(value):
        return value

    result = echo("sensitive")
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert record.args == record.kwargs == record.result == ""
    settings.DJ_HUEY_PANEL_SETTINGS = {
        "TRACK_TASKS": True,
        "HISTORY_STORE_PAYLOADS": True,
        "PAYLOAD_MAX_LENGTH": 10,
    }
    result = echo("x" * 100)
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert len(record.result) == 11 and record.result.endswith("…")


def test_tracker_registration_is_idempotent_and_supports_immediate_mode():
    huey = MemoryHuey("immediate", immediate=True)
    register_tracker("immediate", huey)
    register_tracker("immediate", huey)

    @huey.task()
    def noop():
        return None

    result = noop()
    record = TaskRecord.objects.get(task_id=result.id)
    assert record.status == "SUCCESS" and record.attempt_count == 1
    assert record.result == "None"


@pytest.mark.parametrize("retries", [0, 1, 2])
def test_pre_execute_cancellation_closes_attempt(huey, retries):
    @huey.task(retries=retries)
    def canceled():
        return "should never execute"

    @huey.pre_execute(name="cancel_test")
    def cancel(task):
        raise CancelExecution()

    try:
        result = canceled()
        huey.execute(huey.dequeue())
        record = TaskRecord.objects.get(task_id=result.id)
        assert record.status == "CANCELED" and record.date_done
        assert record.attempts.get().status == "CANCELED"
        assert record.attempts.get().date_done
        assert huey.pending_count() == huey.scheduled_count() == 0
    finally:
        huey.unregister_pre_execute("cancel_test")


@pytest.mark.parametrize("retry", [True, False])
def test_cancellation_in_task_only_retries_when_huey_requeues(huey, retry):
    calls = []

    @huey.task(retries=1)
    def cancel_once():
        calls.append(True)
        if len(calls) == 1:
            raise CancelExecution(retry=retry)
        return "done"

    result = cancel_once()
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert record.attempts.get().status == "CANCELED"
    if retry:
        assert record.status == "RETRY" and record.date_done is None
        assert huey.pending_count() == 1
        huey.execute(huey.dequeue())
        record.refresh_from_db()
        assert record.status == "SUCCESS" and record.attempt_count == 2
    else:
        assert record.status == "CANCELED" and record.date_done
        assert huey.pending_count() == 0


def test_lock_rejection_records_attempt_and_retries(huey):
    @huey.task(retries=1)
    @huey.lock_task("history-lock-test")
    def locked_task():
        return "done"

    result = locked_task()
    with huey.lock_task("history-lock-test"):
        huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert record.status == "RETRY" and record.date_done is None
    assert record.attempts.get().status == "LOCKED"
    assert huey.pending_count() == 1
    huey.execute(huey.dequeue())
    record.refresh_from_db()
    assert record.status == "SUCCESS" and record.attempt_count == 2


def test_tasks_without_result_storage_still_have_history():
    huey = MemoryHuey("no-results", results=False)
    register_tracker("no-results", huey)

    @huey.task()
    def noop():
        return None

    assert noop() is None
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(queue="no-results")
    assert record.status == "SUCCESS" and record.result == "None"


def test_history_failure_does_not_break_tasks_or_other_receivers(huey):
    observed = []

    def receiver(signal, task, **kwargs):
        observed.append(signal)

    huey.signal()(receiver)

    @huey.task()
    def noop():
        return 42

    try:
        with (
            patch("dj_huey_panel.history.tracking.store_signal", side_effect=RuntimeError("db down")),
            patch("dj_huey_panel.history.tracking.store_outcome", side_effect=RuntimeError("db down")),
        ):
            result = noop()
            huey.execute(huey.dequeue())
        assert result.get() == 42
        assert observed == ["enqueued", "executing", "complete"]
    finally:
        huey.disconnect_signal(receiver)


def test_purge_preserves_live_tasks_and_recent_history():
    old = timezone.now() - timedelta(days=10)
    completed = TaskRecord.objects.create(queue="default", task_id="old", name="task", status="SUCCESS", date_done=old)
    live = TaskRecord.objects.create(queue="default", task_id="live", name="task", status="RETRY")
    recent = TaskRecord.objects.create(
        queue="default", task_id="new", name="task", status="SUCCESS", date_done=timezone.now()
    )
    call_command("purge_huey_history", days=7, dry_run=True, stdout=StringIO())
    assert TaskRecord.objects.filter(pk=completed.pk).exists()
    call_command("purge_huey_history", days=7, stdout=StringIO())
    assert set(TaskRecord.objects.values_list("pk", flat=True)) == {live.pk, recent.pk}
