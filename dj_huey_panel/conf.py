from datetime import timezone as dt_timezone

from django.apps import apps
from django.conf import settings
from django.templatetags.static import static
from django.utils import timezone
from django.utils.html import format_html, mark_safe

DEFAULTS = {
    "LOAD_DEFAULT_CSS": True,
    "EXTRA_CSS": [],
    "BACKEND": "dj_huey_panel.backends.HueyBackend",
    "INSPECTION_LIMIT": 500,
    "TRACK_TASKS": False,
    "HISTORY_STORE_PAYLOADS": False,
    "PAYLOAD_MAX_LENGTH": 4000,
    "HISTORY_RETENTION_DAYS": 7,
    "HISTORY_PURGE_BATCH_SIZE": 500,
    "VIEW_PERMISSION": None,
    "REDACT_TASK_DATA": None,
}


def get_config(key=None):
    config = {**DEFAULTS, **getattr(settings, "DJ_HUEY_PANEL_SETTINGS", {})}
    return config if key is None else config[key]


def history_enabled():
    return get_config("TRACK_TASKS") and apps.is_installed("dj_huey_panel.history")


def display_value(value):
    try:
        text = repr(value)
    except Exception:
        text = "<value cannot be displayed>"
    limit = get_config("PAYLOAD_MAX_LENGTH")
    return text if len(text) <= limit else text[:limit] + "…"


def normalize_eta(eta, utc):
    if eta is None:
        return None
    if timezone.is_naive(eta):
        source_zone = dt_timezone.utc if utc else timezone.get_default_timezone()
        eta = timezone.make_aware(eta, source_zone)
    return eta if settings.USE_TZ else timezone.make_naive(eta, timezone.get_default_timezone())


def get_css_context():
    links = []
    for path in get_config("EXTRA_CSS"):
        url = path if path.startswith(("http://", "https://", "//")) else static(path)
        links.append(format_html('<link rel="stylesheet" href="{}">', url))
    return {
        "dj_cr_load_default_css": get_config("LOAD_DEFAULT_CSS"),
        "dj_cr_extra_css": mark_safe("\n".join(links)),
    }
