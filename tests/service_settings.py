"""Settings used only by the isolated Redis/PostgreSQL process tests."""

import os

from psycopg.conninfo import conninfo_to_dict
from redis import ConnectionPool

from .process_settings import *  # noqa: F403

database = conninfo_to_dict(os.environ["HUEY_PANEL_TEST_DATABASE_DSN"])
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": database.pop("dbname"),
        "USER": database.pop("user", ""),
        "PASSWORD": database.pop("password", ""),
        "HOST": database.pop("host", ""),
        "PORT": database.pop("port", ""),
        "OPTIONS": database,
    }
}
DJANGO_HUEY = {
    "default": "default",
    "queues": {
        name: {
            "huey_class": "huey.RedisHuey",
            "name": f"{os.environ['HUEY_PANEL_TEST_NAMESPACE']}_{name}",
            "immediate": False,
            "connection": {
                "connection_pool": ConnectionPool.from_url(
                    os.environ["HUEY_PANEL_TEST_REDIS_URL"], socket_connect_timeout=2, socket_timeout=5
                ),
                "read_timeout": 1,
            },
            "consumer": {"workers": 2, "worker_type": "thread", "periodic": False},
        }
        for name in ("default", "emails")
    },
}
