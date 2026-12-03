"""Settings for isolated Django application/consumer smoke tests."""

import os
from pathlib import Path

from .settings import *  # noqa: F403

DATA_DIR = Path(os.environ["HUEY_PANEL_TEST_DIR"])
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": DATA_DIR / "django.db"}}
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_huey",
    "dj_huey_panel",
    "dj_huey_panel.history",
    "tests.processapp",
    "app",
]
ROOT_URLCONF = "example_project.urls"
DJANGO_HUEY = {
    "default": "default",
    "queues": {
        name: {
            "huey_class": "huey.SqliteHuey",
            "name": name,
            "immediate": False,
            "connection": {"filename": str(DATA_DIR / f"{name}.db")},
            "consumer": {"workers": 1, "worker_type": "thread", "periodic": False},
        }
        for name in ("default", "emails")
    },
}
