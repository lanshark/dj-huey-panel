"""Best-effort task telemetry, registered in Django web and consumer processes."""

import logging
import traceback

from django.db import connection, transaction
from django.utils import timezone
from huey import exceptions as huey_exceptions
from huey.exceptions import CancelExecution, RetryTask, TaskLockedException

from dj_huey_panel.conf import get_config, history_enabled, normalize_eta
from dj_huey_panel.payloads import task_value

from .health import report_recording_failure

logger = logging.getLogger(__name__)


def _record(name, huey, task):
    from .models import TaskRecord

    task_name = huey._registry.task_to_string(type(task))
    if connection.vendor == "sqlite":
        # SQLite has no row-level SELECT FOR UPDATE. Acquire its write lock
        # before reading: concurrent deferred read-to-write upgrades can fail
        # immediately with SQLITE_BUSY, regardless of the busy timeout.
        TaskRecord.objects.filter(queue=name, task_id=task.id).update(name=task_name)
    record, _ = TaskRecord.objects.get_or_create(
        queue=name,
        task_id=task.id,
        defaults={"name": task_name},
    )
    return TaskRecord.objects.select_for_update().get(pk=record.pk)


def store_signal(name, huey, signal, task, exc=None):
    from .models import TaskAttempt

    states = {
        "enqueued": "PENDING",
        "scheduled": "SCHEDULED",
        "executing": "STARTED",
        "complete": "SUCCESS",
        "retrying": "RETRY",
        "revoked": "REVOKED",
        "expired": "EXPIRED",
        "canceled": "CANCELED",
        "locked": "LOCKED",
        "interrupted": "INTERRUPTED",
        "timeout": "TIMEOUT",
        "rate-limited": "RATE_LIMITED",
        "error": "FAILURE",
    }
    if signal not in states:
        return
    now = timezone.now()
    with transaction.atomic():
        record = _record(name, huey, task)
        record.status = states[signal]
        record.eta = normalize_eta(task.eta, huey.utc)
        record.retries = task.retries
        if get_config("HISTORY_STORE_PAYLOADS"):
            record.args = task_value(task.args, field="args", queue=name, task_name=record.name)
            record.kwargs = task_value(task.kwargs, field="kwargs", queue=name, task_name=record.name)
        if signal == "executing":
            record.attempt_count += 1
            record.date_started = now
            record.date_done = None
            record.error = record.traceback = record.result = ""
            TaskAttempt.objects.create(record=record, number=record.attempt_count, date_started=now)
        elif signal == "error":
            record.error = task_value(exc, field="error", queue=name, task_name=record.name)
            if get_config("HISTORY_STORE_PAYLOADS"):
                record.traceback = task_value(
                    "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
                    field="traceback",
                    queue=name,
                    task_name=record.name,
                    stored=True,
                )
            if task.retries:
                record.status = "RETRY"
        elif signal in ("enqueued", "scheduled") and record.attempt_count:
            record.status = "RETRY"
        # Cancellation can originate in a pre-execute hook, where Huey never
        # retries even when task.retries is positive. Only SIGNAL_RETRYING
        # establishes a retry after a cancellation or lock rejection.

        terminal = record.status in {
            "SUCCESS",
            "FAILURE",
            "REVOKED",
            "EXPIRED",
            "CANCELED",
            "LOCKED",
            "INTERRUPTED",
            "TIMEOUT",
            "RATE_LIMITED",
        }
        record.date_done = now if terminal else None
        record.save()
        if signal in ("interrupted", "canceled", "locked", "timeout", "rate-limited"):
            record.attempts.filter(number=record.attempt_count).update(status=states[signal], date_done=now)


def store_outcome(name, huey, task, value, exc):
    from .models import TaskAttempt

    with transaction.atomic():
        record = _record(name, huey, task)
        # post_execute receives the value directly, so no result-store reads
        # are needed (including for results=False and None-returning tasks).
        result = (
            task_value(value, field="result", queue=name, task_name=record.name)
            if get_config("HISTORY_STORE_PAYLOADS")
            else ""
        )
        if exc is None:
            status = "SUCCESS"
        elif isinstance(exc, RetryTask):
            status = "RETRY"
        elif isinstance(exc, CancelExecution):
            status = "CANCELED"
        elif isinstance(exc, TaskLockedException):
            status = "LOCKED"
        # These exception classes are absent from Huey 2.6.
        elif isinstance(exc, getattr(huey_exceptions, "TaskTimeout", ())):
            status = "TIMEOUT"
        elif isinstance(exc, getattr(huey_exceptions, "RateLimitExceeded", ())):
            status = "RATE_LIMITED"
        else:
            status = "FAILURE"
        error = task_value(exc, field="error", queue=name, task_name=record.name) if exc is not None else ""
        TaskAttempt.objects.filter(record=record, number=record.attempt_count).update(
            status=status,
            result=result if exc is None else "",
            error=error,
            date_done=timezone.now(),
        )
        record.result = result if exc is None else ""
        if exc is not None:
            record.error = error
        record.save(update_fields=("result", "error"))


def register_tracker(name, huey):
    if getattr(huey, "_dj_huey_panel_tracker", None) is not None:
        return

    def receiver(signal, task, exc=None):
        if not history_enabled():
            return
        try:
            # Consumers can remain idle longer than Django's connection lifetime.
            # Keep application transactions intact, including immediate tasks.
            if signal != "enqueued" and not connection.in_atomic_block:
                connection.close_if_unusable_or_obsolete()
            store_signal(name, huey, signal, task, exc)
        except Exception as error:
            # Monitoring must never interrupt enqueueing or the other receivers.
            report_recording_failure(huey, operation=signal, error_type=type(error).__name__)
            logger.exception("Unable to record Huey signal for %s", name)

    def outcome(task, value, exc):
        if not history_enabled():
            return
        try:
            store_outcome(name, huey, task, value, exc)
        except Exception as error:
            report_recording_failure(huey, operation="outcome", error_type=type(error).__name__)
            logger.exception("Unable to record Huey outcome for %s", name)

    huey.signal()(receiver)
    huey.post_execute(name="dj_huey_panel_history")(outcome)
    huey._dj_huey_panel_tracker = (receiver, outcome)
