from .process_settings import *  # noqa: F403
from .process_settings import DATA_DIR

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "huey.contrib.djhuey",
    "dj_huey_panel",
]
HUEY = {
    "huey_class": "huey.SqliteHuey",
    "name": "native",
    "immediate": False,
    "connection": {"filename": str(DATA_DIR / "native.db")},
}
DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}
