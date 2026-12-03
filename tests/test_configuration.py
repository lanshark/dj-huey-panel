import sys
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from huey import MemoryHuey

from dj_huey_panel.apps import check_panel_settings
from dj_huey_panel.backends import HueyBackend
from dj_huey_panel.conf import get_config, normalize_eta
from dj_huey_panel.queues import get_queue, queue_names


def test_inspection_needs_no_database_when_history_is_disabled(settings, huey):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}

    @huey.task()
    def noop():
        pass

    result = noop()
    assert HueyBackend("default", huey).get_tasks().page.object_list[0]["id"] == result.id
    assert not check_panel_settings(None)


def test_native_djhuey_resolves_existing_instance():
    instance = MemoryHuey("native")
    with (
        patch("dj_huey_panel.queues.integration", return_value="djhuey"),
        patch.dict(sys.modules, {"huey.contrib.djhuey": SimpleNamespace(HUEY=instance)}),
    ):
        assert queue_names() == ["default"]
        assert get_queue() is instance


def test_settings_merge_and_validation(settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"INSPECTION_LIMIT": 0, "PAYLOAD_MAX_LENGTH": -1}
    assert get_config("LOAD_DEFAULT_CSS") is True
    assert len(check_panel_settings(None)) == 2


def test_purge_batch_size_must_be_positive(settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"HISTORY_PURGE_BATCH_SIZE": 0}
    assert [error.id for error in check_panel_settings(None)] == ["dj_huey_panel.E002"]


def test_tracking_requires_history_app(settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": True}
    with patch("dj_huey_panel.conf.apps.is_installed", return_value=False):
        errors = check_panel_settings(None)
    assert errors[0].id == "dj_huey_panel.E001"


@pytest.mark.parametrize("permission", ["", "missing_app", ".view_panel", "app.", False])
def test_invalid_permission_is_reported(settings, permission):
    settings.DJ_HUEY_PANEL_SETTINGS = {"VIEW_PERMISSION": permission}
    assert [error.id for error in check_panel_settings(None)] == ["dj_huey_panel.E003"]


@pytest.mark.parametrize("hook", [42, "missing_redactor.function", "dj_huey_panel.conf.DEFAULTS"])
def test_invalid_redactor_is_reported(settings, hook):
    settings.DJ_HUEY_PANEL_SETTINGS = {"REDACT_TASK_DATA": hook}
    assert [error.id for error in check_panel_settings(None)] == ["dj_huey_panel.E004"]


@pytest.mark.parametrize("use_tz", [True, False])
def test_huey_utc_eta_is_converted_for_django_timezone(settings, use_tz):
    settings.TIME_ZONE = "America/New_York"
    settings.USE_TZ = use_tz
    result = normalize_eta(datetime(2026, 11, 30, 12), utc=True)
    if use_tz:
        from django.utils import timezone

        assert timezone.localtime(result).hour == 7
    else:
        assert result.hour == 7 and result.tzinfo is None
