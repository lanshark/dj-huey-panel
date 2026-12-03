"""Copied outside the checkout by check_wheel.py before it is executed."""

import importlib.util
import sys
from datetime import timedelta
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory


def redact(text, *, field, queue, task_name):
    return text.replace("wheel-secret", "[filtered]")


def main():
    from django.conf import settings

    integration = sys.argv[1]
    assert (importlib.util.find_spec("django_huey") is not None) == (integration == "named")
    with TemporaryDirectory(prefix="huey-smoke-data-") as temporary:
        settings.configure(
            SECRET_KEY="wheel-smoke-test",
            ALLOWED_HOSTS=["testserver"],
            USE_TZ=True,
            ROOT_URLCONF=__name__,
            STATIC_URL="/static/",
            STATIC_ROOT=str(Path(temporary) / "static"),
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
            PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
            INSTALLED_APPS=[
                "django.contrib.admin",
                "django.contrib.auth",
                "django.contrib.contenttypes",
                "django.contrib.sessions",
                "django.contrib.messages",
                "django.contrib.staticfiles",
                "django_huey" if integration == "named" else "huey.contrib.djhuey",
                "dj_huey_panel",
                "dj_huey_panel.history",
            ],
            MIDDLEWARE=[
                "django.contrib.sessions.middleware.SessionMiddleware",
                "django.contrib.auth.middleware.AuthenticationMiddleware",
                "django.contrib.messages.middleware.MessageMiddleware",
            ],
            TEMPLATES=[
                {
                    "BACKEND": "django.template.backends.django.DjangoTemplates",
                    "APP_DIRS": True,
                    "OPTIONS": {
                        "context_processors": [
                            "django.template.context_processors.request",
                            "django.contrib.auth.context_processors.auth",
                            "django.contrib.messages.context_processors.messages",
                        ]
                    },
                }
            ],
            HUEY={"huey_class": "huey.MemoryHuey", "name": "native", "immediate": False},
            DJANGO_HUEY={
                "default": "default",
                "queues": {"default": {"huey_class": "huey.MemoryHuey", "name": "named", "immediate": False}},
            },
            DJ_HUEY_PANEL_SETTINGS={
                "TRACK_TASKS": True,
                "HISTORY_STORE_PAYLOADS": True,
                "REDACT_TASK_DATA": redact,
                "VIEW_PERMISSION": "dj_huey_panel.view_panel",
            },
        )
        import django

        django.setup()
        from django.contrib import admin
        from django.contrib.auth import get_user_model
        from django.contrib.auth.models import Permission
        from django.contrib.staticfiles import finders
        from django.core.management import call_command
        from django.template.loader import get_template
        from django.test import Client
        from django.urls import include, path
        from django.utils import timezone
        from huey import exceptions as huey_exceptions
        from huey.exceptions import TaskException

        import dj_huey_panel
        from dj_huey_panel.history.health import read_recording_health, report_recording_failure
        from dj_huey_panel.history.models import TaskRecord
        from dj_huey_panel.queues import get_queue

        global urlpatterns
        urlpatterns = [path("panel/", include("dj_huey_panel.urls")), path("admin/", admin.site.urls)]
        package_path = Path(dj_huey_panel.__file__).resolve()
        assert Path(sys.prefix).resolve() in package_path.parents, package_path
        call_command("check", verbosity=0)
        call_command("migrate", verbosity=0)
        call_command("makemigrations", check=True, dry_run=True, verbosity=0)
        for template in (
            "base",
            "index",
            "queues",
            "queue_detail",
            "tasks",
            "task_detail",
            "workers",
            "configuration",
            "periodic_tasks",
        ):
            get_template(f"admin/dj_huey_panel/{template}.html")
        asset = finders.find("dj_huey_panel/css/styles.css")
        assert asset and Path(sys.prefix).resolve() in Path(asset).resolve().parents
        call_command("collectstatic", interactive=False, verbosity=0)
        assert (Path(temporary) / "static/dj_huey_panel/css/styles.css").is_file()

        user = get_user_model().objects.create_user("smoke-staff", is_staff=True)
        client = Client()
        client.force_login(user)
        assert client.get("/panel/").status_code == 403
        user.user_permissions.add(
            Permission.objects.get(content_type__app_label="dj_huey_panel", codename="view_panel")
        )
        huey = get_queue()

        @huey.task()
        def echo(value):
            return value

        result = echo("wheel-secret")
        assert client.get("/panel/tasks/").status_code == 200
        huey.execute(huey.dequeue())
        for suffix in (
            "",
            "tasks/",
            "queues/",
            "queues/default/",
            "periodic/",
            "workers/",
            "configuration/",
            f"tasks/{result.id}/",
        ):
            response = client.get("/panel/" + suffix)
            assert response.status_code == 200, suffix
            assert b"wheel-secret" not in response.content, suffix
        record = TaskRecord.objects.get(task_id=result.id)
        assert "wheel-secret" not in record.args + record.result
        report_recording_failure(huey, operation="outcome", error_type="DatabaseError")
        assert b"History recording needs attention" in client.get("/panel/").content
        assert read_recording_health(huey)["status"] == "failure"
        call_command("clear_huey_history_health", queue="default", stdout=StringIO())
        assert read_recording_health(huey)["status"] == "no_failures"
        old_record = TaskRecord.objects.create(
            queue="default", task_id="old-task", status="SUCCESS", date_done=timezone.now() - timedelta(days=30)
        )
        call_command("purge_huey_history", days=7, batch_size=1, stdout=StringIO())
        assert not TaskRecord.objects.filter(pk=old_record.pk).exists()
        assert TaskRecord.objects.filter(pk=record.pk).exists()
        assert result.get() == "wheel-secret"

        if hasattr(huey_exceptions, "TaskTimeout"):

            @huey.task()
            def timeout_failure() -> None:
                raise huey_exceptions.TaskTimeout("wheel-secret")

            @huey.task()
            def rate_limit_failure() -> None:
                raise huey_exceptions.RateLimitExceeded("wheel-secret", 0, retry=False)

            for enqueue, expected in ((timeout_failure, "TIMEOUT"), (rate_limit_failure, "RATE_LIMITED")):
                failure = enqueue()
                huey.execute(huey.dequeue())
                record = TaskRecord.objects.get(task_id=failure.id)
                assert record.status == expected and record.date_done is not None
                assert record.attempts.get().status == expected
                assert "wheel-secret" not in record.error
                response = client.get(f"/panel/tasks/{failure.id}/")
                assert response.status_code == 200 and expected.encode() in response.content
                assert b"wheel-secret" not in response.content
                try:
                    failure.get()
                except TaskException as error:
                    assert "wheel-secret" in str(error)
                else:
                    raise AssertionError("Expected preserved application error")
        print(
            f"Installed wheel passed: {integration} integration, migrations, permissions, redaction, "
            "history health, cleanup, templates, static files"
        )


if __name__ == "__main__":
    main()
