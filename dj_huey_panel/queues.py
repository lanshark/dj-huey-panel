"""Resolve existing Huey instances without constructing competing registries."""

from django.apps import apps
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.utils.module_loading import autodiscover_modules


def integration():
    if apps.is_installed("django_huey"):
        return "django_huey"
    if apps.is_installed("huey.contrib.djhuey"):
        return "djhuey"
    raise ImproperlyConfigured("Add django_huey or huey.contrib.djhuey to INSTALLED_APPS.")


def queue_names():
    if integration() == "django_huey":
        from django_huey import config

        # django-huey has no public enumeration API. Include dynamically added
        # queues rather than only the original settings.
        return list(config.hueys_setting)
    return ["default"]


def default_queue_name():
    names = queue_names()
    if not names:
        raise ImproperlyConfigured("No Huey queues are configured.")
    if integration() == "django_huey":
        from django_huey import config

        return config.default_queue or names[0]
    return "default"


def get_queue(name=None):
    name = default_queue_name() if name is None else name
    if name not in queue_names():
        raise KeyError(name)
    if integration() == "django_huey":
        from django_huey import get_queue as resolve

        return resolve(name)
    from huey.contrib.djhuey import HUEY

    return HUEY


def consumer_settings(name):
    if integration() == "django_huey":
        config = settings.DJANGO_HUEY.get("queues", {}).get(name, {})
    else:
        config = getattr(settings, "HUEY", {})
    if not isinstance(config, dict):
        return {}
    consumer = config.get("consumer", {})
    keys = (
        "workers",
        "worker_type",
        "periodic",
        "scheduler_interval",
        "check_worker_health",
        "health_check_interval",
    )
    return {key: consumer[key] for key in keys if key in consumer}


def discover_tasks():
    # Web processes need the task registry for deserializing queue snapshots.
    autodiscover_modules("tasks")
