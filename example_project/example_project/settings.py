import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = "example-only-do-not-use-in-production"
DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]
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
    "app",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "example_project.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]
WSGI_APPLICATION = "example_project.wsgi.application"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}
AUTH_PASSWORD_VALIDATORS = []
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# SQLite Huey works across the web and consumer processes without Redis.
# Set HUEY_REDIS_URL to use Redis instead (including under Docker Compose).
def queue_config(name):
    redis_url = os.environ.get("HUEY_REDIS_URL")
    return {
        "huey_class": "huey.RedisHuey" if redis_url else "huey.SqliteHuey",
        "name": name,
        "connection": {"url": redis_url} if redis_url else {"filename": str(BASE_DIR / f"{name}.huey.db")},
        "immediate": False,
        "consumer": {"workers": 2, "worker_type": "thread", "periodic": True},
    }


DJANGO_HUEY = {
    "default": "default",
    "queues": {
        "default": queue_config("example_default"),
        "emails": queue_config("example_emails"),
    },
}
DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": True, "HISTORY_STORE_PAYLOADS": True}
