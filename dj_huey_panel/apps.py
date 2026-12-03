from django.apps import AppConfig
from django.core.checks import Error, register


@register()
def check_panel_settings(app_configs, **kwargs):
    from .conf import get_config, history_enabled

    errors = []
    if get_config("TRACK_TASKS") and not history_enabled():
        errors.append(
            Error(
                "TRACK_TASKS requires dj_huey_panel.history in INSTALLED_APPS.",
                id="dj_huey_panel.E001",
            )
        )
    for key in ("INSPECTION_LIMIT", "PAYLOAD_MAX_LENGTH", "HISTORY_RETENTION_DAYS", "HISTORY_PURGE_BATCH_SIZE"):
        value = get_config(key)
        if type(value) is not int or value < 1:
            errors.append(Error(f"{key} must be a positive integer.", id="dj_huey_panel.E002"))
    permission = get_config("VIEW_PERMISSION")
    if permission is not None and (
        not isinstance(permission, str)
        or len(permission.split(".")) != 2
        or not all(permission.split("."))
        or any(character.isspace() for character in permission)
    ):
        errors.append(Error("VIEW_PERMISSION must be an app_label.codename string or None.", id="dj_huey_panel.E003"))
    from .payloads import get_redactor

    try:
        get_redactor()
    except (ImportError, AttributeError, TypeError, ValueError):
        errors.append(Error("REDACT_TASK_DATA must resolve to a callable, or be None.", id="dj_huey_panel.E004"))
    return errors


class DjHueyPanelConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "dj_huey_panel"
    verbose_name = "DJ Huey Panel"

    def ready(self):
        from .conf import history_enabled

        if history_enabled():
            from .history.tracking import register_tracker
            from .queues import get_queue, queue_names

            for name in queue_names():
                register_tracker(name, get_queue(name))
