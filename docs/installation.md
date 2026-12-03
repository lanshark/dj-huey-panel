# Installation

For named queues, install from the repository with
`python -m pip install -e '.[django-huey]'`. Use
`python -m pip install -e '.[django-huey,redis]'` for Redis storage.

Add `django_huey` and `dj_huey_panel` to `INSTALLED_APPS` alongside the normal
Django Admin dependencies. Keep your existing `DJANGO_HUEY` queue configuration.

```python
urlpatterns = [
    path("admin/dj-huey-panel/", include("dj_huey_panel.urls")),
    path("admin/", admin.site.urls),
]
```

Active staff users can open the panel from Django Admin. Run a consumer for each
queue with `python manage.py djangohuey --queue QUEUE_ALIAS`.

For native Huey integration, install `huey.contrib.djhuey` instead of
`django_huey`, configure `HUEY`, and use `run_huey`. The panel alias is `default`.
Use the base package (`python -m pip install -e .`) for this integration, adding
the `redis` extra if needed. `django-huey` is an optional dependency.

For history, also install `dj_huey_panel.history`, set `TRACK_TASKS=True` in
`DJ_HUEY_PANEL_SETTINGS`, and run `python manage.py migrate`. Restart web and
consumer processes. Inspecting queues alone needs no history tables.

The default access policy allows active staff users. Set `VIEW_PERMISSION` to
`dj_huey_panel.view_panel` in `DJ_HUEY_PANEL_SETTINGS` to require the panel's
permission as well. Run migrations and grant that permission to users or groups.
See [Configuration](configuration.md) for access and payload redaction controls.
