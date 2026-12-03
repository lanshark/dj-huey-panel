import logging
from unittest.mock import patch

import pytest
from django.core.paginator import Paginator
from django.urls import reverse
from django.utils import timezone
from django.utils.safestring import SafeData, mark_safe

from dj_huey_panel.backends import HueyBackend, TaskListPage
from dj_huey_panel.history.models import TaskAttempt, TaskRecord
from dj_huey_panel.payloads import task_value

pytestmark = pytest.mark.django_db
SECRET = "hidden-token"


def redact_tokens(text, *, field, queue, task_name):
    return text.replace(SECRET, "[filtered]")


@pytest.mark.parametrize("hook", [redact_tokens, "tests.test_payloads.redact_tokens"])
def test_live_data_and_stored_history_are_redacted(huey, settings, staff_client, hook):
    settings.DJ_HUEY_PANEL_SETTINGS = {
        "TRACK_TASKS": True,
        "HISTORY_STORE_PAYLOADS": True,
        "REDACT_TASK_DATA": hook,
    }

    @huey.task()
    def echo(value, token=None):
        return value

    result = echo(SECRET, token=SECRET)
    backend = HueyBackend("default", huey)
    assert SECRET not in repr(backend.get_tasks().page.object_list)
    response = staff_client.get(reverse("dj_huey_panel:task_detail", args=[result.id]))
    assert SECRET.encode() not in response.content
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert SECRET not in record.args + record.kwargs + record.result
    assert "[filtered]" in record.result
    detail, error = backend.get_task_detail(result.id)
    assert SECRET not in repr(detail) and not error
    assert result.get() == SECRET


def test_result_only_lookup_redacts_without_consuming_the_result(huey, settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"REDACT_TASK_DATA": redact_tokens}
    huey.put_result("result-only", SECRET)
    detail, error = HueyBackend("default", huey).get_task_detail("result-only")
    assert "[filtered]" in detail["result"] and not error
    assert SECRET not in detail["result"]
    assert huey.result("result-only") == SECRET


def test_errors_tracebacks_and_attempts_are_redacted(huey, settings):
    from huey.exceptions import TaskException

    settings.DJ_HUEY_PANEL_SETTINGS = {
        "TRACK_TASKS": True,
        "HISTORY_STORE_PAYLOADS": True,
        "REDACT_TASK_DATA": redact_tokens,
    }

    @huey.task()
    def fail(value):
        raise ValueError(value)

    result = fail(SECRET)
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert SECRET not in record.error + record.traceback + record.attempts.get().error
    settings.DJ_HUEY_PANEL_SETTINGS = {"REDACT_TASK_DATA": redact_tokens}
    detail, error = HueyBackend("default", huey).get_task_detail(result.id)
    assert "[filtered]" in detail["error"] and not error
    with pytest.raises(TaskException) as exception:
        result.get()
    assert SECRET in exception.value.metadata["error"]


def test_redaction_also_applies_to_existing_history(huey, settings):
    record = TaskRecord.objects.create(
        queue="default",
        task_id="legacy",
        name="legacy.task",
        status="FAILURE",
        args=SECRET,
        kwargs=SECRET,
        result=SECRET,
        error=SECRET,
        traceback=SECRET,
    )
    TaskAttempt.objects.create(
        record=record, number=1, status="FAILURE", error=SECRET, result=SECRET, date_started=timezone.now()
    )
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": True, "REDACT_TASK_DATA": redact_tokens}
    backend = HueyBackend("default", huey)
    assert SECRET not in repr(backend.get_tasks("history").page.object_list)
    assert SECRET not in repr(backend.get_task_detail("legacy")[0])
    record.refresh_from_db()
    assert record.error == SECRET  # Display policy does not rewrite old rows.


def test_redaction_happens_before_truncation(settings):
    value = "sensitive-value-that-exceeds-the-limit"

    def redact(text, **metadata):
        assert text == repr(value)
        assert metadata == {"field": "kwargs", "queue": "emails", "task_name": "app.send"}
        return "filtered"

    settings.DJ_HUEY_PANEL_SETTINGS = {"PAYLOAD_MAX_LENGTH": 10, "REDACT_TASK_DATA": redact}
    assert task_value(value, field="kwargs", queue="emails", task_name="app.send") == "filtered"


@pytest.mark.parametrize("failure", ["exception", "nontext", "import"])
def test_redaction_fails_closed_without_logging_payloads(settings, caplog, failure):
    def broken(text, **metadata):
        if failure == "exception":
            raise ValueError(text)
        return None

    hook = "missing_redactor.function" if failure == "import" else broken
    settings.DJ_HUEY_PANEL_SETTINGS = {"REDACT_TASK_DATA": hook}
    with caplog.at_level(logging.ERROR, logger="dj_huey_panel.payloads"):
        text = task_value(SECRET, field="result", queue="default", task_name="app.task")
    assert text == "[redacted]"
    assert SECRET not in caplog.text


def test_failing_hook_never_persists_original_payload(huey, settings):
    def broken(text, **metadata):
        raise ValueError(text)

    settings.DJ_HUEY_PANEL_SETTINGS = {
        "TRACK_TASKS": True,
        "HISTORY_STORE_PAYLOADS": True,
        "REDACT_TASK_DATA": broken,
    }

    @huey.task()
    def echo(value):
        return value

    result = echo(SECRET)
    huey.execute(huey.dequeue())
    record = TaskRecord.objects.get(task_id=result.id)
    assert record.args == record.result == record.attempts.get().result == "[redacted]"
    assert result.get() == SECRET


def test_redactor_output_keeps_html_autoescaping(settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"REDACT_TASK_DATA": lambda text, **metadata: mark_safe("<script>bad()</script>")}
    text = task_value("value", field="result", queue="default", task_name="app.task")
    assert not isinstance(text, SafeData)


@pytest.mark.parametrize("page", ["tasks", "task_detail"])
def test_custom_backends_cannot_bypass_display_redaction(staff_client, settings, page):
    settings.DJ_HUEY_PANEL_SETTINGS = {"REDACT_TASK_DATA": redact_tokens}
    task = {
        "id": "custom",
        "name": "custom.task",
        "args": SECRET,
        "kwargs": SECRET,
        "result": SECRET,
        "error": SECRET,
        "traceback": SECRET,
        "attempts_detail": [{"number": 1, "error": SECRET, "result": SECRET}],
    }
    with patch("dj_huey_panel.views.get_backend") as backend:
        backend.return_value.name = "default"
        backend.return_value.get_task_detail.return_value = task, ""
        backend.return_value.get_tasks.return_value = TaskListPage(Paginator([task], 50).get_page(1))
        kwargs = {"task_id": "custom"} if page == "task_detail" else {}
        response = staff_client.get(reverse(f"dj_huey_panel:{page}", kwargs=kwargs))
    assert response.status_code == 200
    assert SECRET.encode() not in response.content
    if page == "tasks":
        assert SECRET not in repr(response.context["page"].object_list)
