from io import StringIO
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import OperationalError
from django.urls import reverse
from huey import MemoryHuey

from dj_huey_panel.history.health import HEALTH_KEY, read_recording_health, report_recording_failure
from dj_huey_panel.history.tracking import register_tracker
from dj_huey_panel.queues import get_queue


def test_disabled_tracking_does_not_read_storage(huey, settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}
    with patch.object(huey, "get", side_effect=AssertionError("should not read storage")):
        assert read_recording_health(huey)["status"] == "disabled"


def test_markers_are_queue_scoped_non_destructive_and_payload_free(huey):
    assert read_recording_health(huey)["status"] == "no_failures"
    huey.put_result("app-result", "preserved")
    report_recording_failure(huey, operation="executing", error_type="OperationalError")
    for _ in range(2):
        health = read_recording_health(huey)
        assert health["status"] == "failure"
        assert health["operation"] == "executing"
        assert health["failed_at"].tzinfo is not None
    assert set(huey.get(HEALTH_KEY, peek=True)) == {"version", "failed_at", "operation", "error_type"}
    assert huey.result("app-result") == "preserved"
    assert read_recording_health(get_queue("emails"))["status"] == "no_failures"


@pytest.mark.parametrize("marker", ["invalid", {"version": 1}, {"version": 2}])
def test_invalid_markers_report_unavailable(huey, marker):
    huey.put(HEALTH_KEY, marker)
    assert read_recording_health(huey)["status"] == "unavailable"


def test_storage_failures_do_not_break_task_execution_or_expose_messages(huey):
    with patch.object(huey, "put", side_effect=OperationalError("private detail")):
        report_recording_failure(huey, operation="outcome", error_type="OperationalError")
    with patch.object(huey, "get", side_effect=OperationalError("private detail")):
        health = read_recording_health(huey)
    assert health == {"enabled": True, "status": "unavailable"}


@pytest.mark.parametrize("failing_hook", ["store_signal", "store_outcome"])
def test_tracking_failures_publish_health_and_preserve_task_results(huey, failing_hook):
    @huey.task()
    def echo():
        return "task result"

    with patch(f"dj_huey_panel.history.tracking.{failing_hook}", side_effect=OperationalError("private detail")):
        # The other hook would access the database; isolate it too so this
        # verifies telemetry when no history database is available.
        other = "store_outcome" if failing_hook == "store_signal" else "store_signal"
        with patch(f"dj_huey_panel.history.tracking.{other}"):
            result = echo()
            huey.execute(huey.dequeue())
    assert read_recording_health(huey)["status"] == "failure"
    assert "private detail" not in repr(huey.get(HEALTH_KEY, peek=True))
    assert result.get() == "task result"


def test_failures_can_be_reported_when_task_results_are_disabled():
    huey = MemoryHuey("no-results", results=False)
    register_tracker("no-results", huey)
    report_recording_failure(huey, operation="outcome", error_type="OperationalError")
    assert read_recording_health(huey)["status"] == "failure"


def test_acknowledgment_clears_only_the_selected_queue(huey):
    emails = get_queue("emails")
    for queue in (huey, emails):
        report_recording_failure(queue, operation="outcome", error_type="OperationalError")
    huey.put_result("app-result", 42)
    call_command("clear_huey_history_health", queue="default", stdout=StringIO())
    assert read_recording_health(huey)["status"] == "no_failures"
    assert read_recording_health(emails)["status"] == "failure"
    assert huey.result("app-result") == 42
    with pytest.raises(CommandError, match="Unknown Huey queue"):
        call_command("clear_huey_history_health", queue="missing")


@pytest.mark.django_db
def test_panel_shows_recording_failure_without_exception_payload(staff_client, huey):
    report_recording_failure(huey, operation="executing", error_type="OperationalError")
    response = staff_client.get(reverse("dj_huey_panel:index"))
    assert response.status_code == 200
    assert b"History recording needs attention" in response.content
    assert b"OperationalError" in response.content
    assert b"Task history may be incomplete" in response.content


@pytest.mark.django_db
def test_queues_page_surfaces_failures_outside_the_selected_queue(staff_client):
    report_recording_failure(get_queue("emails"), operation="outcome", error_type="OperationalError")
    response = staff_client.get(reverse("dj_huey_panel:queues"), {"queue": "default"})
    assert response.status_code == 200
    assert response.context["history_health"]["status"] == "no_failures"
    assert b"Needs attention" in response.content and b"OperationalError" in response.content


@pytest.mark.django_db
def test_denied_users_cannot_probe_recording_health(staff_client, settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": True, "VIEW_PERMISSION": "dj_huey_panel.view_panel"}
    with patch("dj_huey_panel.views.read_recording_health") as read:
        assert staff_client.get(reverse("dj_huey_panel:index")).status_code == 403
    read.assert_not_called()
