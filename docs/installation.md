# Installation

The current beta is **0.1.0 beta 2** (`0.1.0b2`), intended for TestPyPI and
GitHub prerelease distribution. Production PyPI publication is excluded.
The instructions below work from a source checkout. For the prerelease wheel,
see the [beta installation commands](releases.md#010-beta); its dependencies
resolve from normal PyPI.

## Requirements

The package requires Python 3.12+, Django 5.2+, and Huey `>=2.6,<4`. Named queues
also require `django-huey>=1.3,<2`; the optional `redis` extra installs `redis>=4`.
Choose a Python version supported by your Django version. The
[CI combinations](development.md#checks) cover selected versions rather than
every possible combination.

The primary baseline is Python 3.12 / Django 5.2 LTS / Huey 2.6. Python 3.14
coverage includes Django 5.2, 6.0, and 6.1 with both Huey majors. Django 6.0 is retained while supported,
with review scheduled by April 2027. Older Python/Django versions are outside
this package's support policy. Huey 3 is supported alongside Huey 2.6 through
the native and named integration paths below; see
[the compatibility policy](adr/0004-support-huey-2-and-3.md).

To select the primary baseline explicitly, add `'Django~=5.2.0'` and
`'huey~=2.6.0'` to an installation command below. Use `'huey>=3,<4'` to select
Huey 3 explicitly. Unpinned commands let pip choose compatible releases from the
declared ranges; retain the supported series used by an existing project.

These instructions assume an existing Django project with Django Admin, auth,
contenttypes, sessions, messages, and staticfiles configured. Keep its normal
Admin middleware, template context processors, and `APP_DIRS=True` (or an
equivalent app template loader).

Run installation commands from this repository checkout, with the project's
virtual environment active. Use one of the integrations below. Existing queue
configurations can be retained; the panel resolves their Huey instances rather
than creating separate queues. Django Control Room and Django Debug Toolbar
are not dependencies.

The supported Admin integration uses Django's default `admin.site`; custom
AdminSite support is not required. Optional history uses the Django `default`
database alias. See the [accepted scope decisions](architecture.md#accepted-scope-decisions).

## Named queues with django-huey

```sh
python -m pip install -e '.[django-huey]'
```

Add these entries to your existing `INSTALLED_APPS`, with the integration before
the panel and your task applications included:

```python
INSTALLED_APPS += ["django_huey", "dj_huey_panel"]
```

For a setup without a separate broker service, configure two SQLite queues in
`settings.py`. These examples use the `BASE_DIR` from Django's generated settings:

```python
DJANGO_HUEY = {
    "default": "default",
    "queues": {
        "default": {
            "huey_class": "huey.SqliteHuey",
            "name": "myapp_default",
            "connection": {"filename": str(BASE_DIR / "default.huey.db")},
            "immediate": False,
            "consumer": {"workers": 2, "worker_type": "thread"},
        },
        "emails": {
            "huey_class": "huey.SqliteHuey",
            "name": "myapp_emails",
            "connection": {"filename": str(BASE_DIR / "emails.huey.db")},
            "immediate": False,
        },
    },
}
```

Use `django_huey` decorators in an installed application's `tasks.py`:

```python
from django_huey import task


@task(queue="emails")
def greeting(name):
    return f"Hello, {name}"
```

Run these in separate terminals using your project's `manage.py`:

```sh
python manage.py djangohuey --queue default
python manage.py djangohuey --queue emails
```

The aliases `default` and `emails` appear in the panel. Storage names such as
`myapp_emails` are separate identifiers. Web and consumer processes must use the
same settings and storage, including the same SQLite files or Redis namespace.

## Native Huey Django integration

Use the base installation for `huey.contrib.djhuey`:

```sh
python -m pip install -e .
```

```python
INSTALLED_APPS += ["huey.contrib.djhuey", "dj_huey_panel"]

HUEY = {
    "huey_class": "huey.SqliteHuey",
    "name": "myapp",
    "connection": {"filename": str(BASE_DIR / "myapp.huey.db")},
    "immediate": False,
    "consumer": {"workers": 2, "worker_type": "thread"},
}
```

In an installed application's `tasks.py`:

```python
from huey.contrib.djhuey import task


@task()
def greeting(name):
    return f"Hello, {name}"
```

Start the consumer with:

```sh
python manage.py run_huey
```

The panel alias is always `default`, independent of `HUEY["name"]`. Native
integration does not require `django-huey`. When both integrations are in
`INSTALLED_APPS`, the panel selects `django_huey`.

## Redis storage

Install `python -m pip install -e '.[django-huey,redis]'` for named queues or
`python -m pip install -e '.[redis]'` for native integration. In the relevant
queue dictionary, replace `huey_class` with `"huey.RedisHuey"` and `connection`
with `{"url": "redis://localhost:6379/0"}`. Run Redis separately and use distinct
storage names for queues sharing that Redis database.

`immediate=False` keeps tasks queued even with Django `DEBUG=True`. In immediate
mode, tasks execute in the calling process and may never appear in a live queue
snapshot. MemoryHuey storage is process-local; use shared storage when a web
process and separate consumers need to inspect the same queues.

## Mount the panel

Include the panel URLs before Django Admin's catch-all:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/dj-huey-panel/", include("dj_huey_panel.urls")),
    path("admin/", admin.site.urls),
]
```

```sh
python manage.py check
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Log into `/admin/`, then open **DJ Huey Panel**, or visit
`/admin/dj-huey-panel/` directly. Active staff users have access by default.
For deployments serving static files separately, include the bundled assets in
your normal `python manage.py collectstatic` and static-file serving process.

## Enable optional execution history

Add the bundled history app after the panel; there is no separate history package
to install:

```python
INSTALLED_APPS += ["dj_huey_panel.history"]

DJ_HUEY_PANEL_SETTINGS = {
    "TRACK_TASKS": True,
    "HISTORY_STORE_PAYLOADS": False,
}
```

Run `python manage.py migrate`, then restart web and consumer processes so they
register the tracker. Select **History** as the Tasks source to see new records.
Tracking starts at enablement and cannot reconstruct previous executions.
Status, timestamps, attempts, and error summaries are recorded; arguments,
return values, and tracebacks require `HISTORY_STORE_PAYLOADS=True`.

Queue inspection needs no history tables. Django Admin still uses its normal
authentication and session database. Run migrations after package upgrades to
install new history indexes or permission changes.

The default access policy allows active staff users. Set `VIEW_PERMISSION` to
`dj_huey_panel.view_panel` in `DJ_HUEY_PANEL_SETTINGS` to require the panel's
permission as well. Run migrations and grant that permission to users or groups.
See [Configuration](configuration.md) for access and payload redaction controls.

## Verify the setup

With your consumer running, open `python manage.py shell` and enqueue the task
defined above, replacing `myapp` with your installed application's module name:

```python
from myapp.tasks import greeting

result = greeting("world")
print(result.id)
```

Select `emails` for the named-queue example or `default` for the native example.
A fast task may leave the live queue before the page loads. If tracking is
enabled, select **History** and search by the printed ID. The detail page should
show `SUCCESS`; the Result field remains empty with the default history payload
setting. Without history, a retained Huey result can still be inspected by the
[direct detail URL](features.md#live-inspection-and-task-lookup).

## Optional Django Control Room discovery

The distribution registers the `dj_control_room.panels` entry point
`dj_huey_panel = dj_huey_panel.panel:HueyPanel`. The normal Admin integration
works without Django Control Room. If you use Control Room, configure that
package separately and retain the panel URL include above.
