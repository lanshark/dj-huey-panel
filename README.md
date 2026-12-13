# Django Huey Panel

**Release status:** **0.1.0 beta 2** (`0.1.0b2`, tag `v0.1.0b2`).
This beta targets TestPyPI and a GitHub prerelease only; it is not a production PyPI release. See [release notes and setup](docs/releases.md).

Inspect Huey task queues from Django Admin, with optional Django Control Room discovery.
Supports named queues from `django-huey` and the single queue provided by
`huey.contrib.djhuey`. Python 3.12+, Django 5.2+, Huey 2.6 or 3.x, and django-huey 1.3.

The primary baseline is Python 3.12 / Django 5.2 LTS / Huey 2.6. CI also covers
Python 3.14 with Django 5.2, 6.0, and 6.1, on both Huey majors. A minimum Huey
3.0.0 lane covers Python 3.12 / Django 5.2. Django 6.0 remains a transitional
compatibility lane, with support-policy review scheduled by April 2027.
See [compatibility coverage and the Huey 3 audit](docs/compatibility.md).

The panel displays pending and scheduled tasks, registered periodic tasks, queue
counts, consumer configuration, and optionally persistent execution history.
Live consumer health requires heartbeat instrumentation and is not provided.

## Install

From this checkout:

```sh
python -m pip install -e '.[django-huey]'
# For named queues with Redis storage:
python -m pip install -e '.[django-huey,redis]'
```

For a project using named queues:

```python
INSTALLED_APPS = [
    # Django admin, auth, sessions, messages, and staticfiles apps ...
    "django_huey",
    "dj_huey_panel",
    # Your applications ...
]

DJANGO_HUEY = {
    "default": "default",
    "queues": {
        "default": {
            "huey_class": "huey.RedisHuey",
            "name": "myapp_default",
            "immediate": False,
            "connection": {"url": "redis://localhost:6379/0"},
            "consumer": {"workers": 2, "worker_type": "thread"},
        },
        "emails": {
            "huey_class": "huey.RedisHuey",
            "name": "myapp_emails",
            "immediate": False,
            "connection": {"url": "redis://localhost:6379/0"},
        },
    },
}
```

Include the URLs before Django's admin catch-all:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/dj-huey-panel/", include("dj_huey_panel.urls")),
    path("admin/", admin.site.urls),
]
```

The DJ Huey Panel entry is visible to active staff users in Django Admin. Every
panel endpoint requires an active staff user. The Control Room entry point is
`dj_control_room.panels` → `dj_huey_panel.panel:HueyPanel`.

Run one consumer per queue:

```sh
python manage.py djangohuey --queue default
python manage.py djangohuey --queue emails
```

For Huey's built-in Django integration, use `huey.contrib.djhuey` in
`INSTALLED_APPS` instead of `django_huey`, configure `HUEY` normally, and run
`python manage.py run_huey`. Its panel queue alias is `default`. If both
integrations are installed, the panel selects `django_huey`.
Native integration needs only the base installation, `python -m pip install -e .`
(add the `redis` extra for Redis storage). The `django-huey` integration is optional.

## Access and redaction

Active staff users have access by default. To require a Django permission as well:

```python
DJ_HUEY_PANEL_SETTINGS = {
    "VIEW_PERMISSION": "dj_huey_panel.view_panel",
    "REDACT_TASK_DATA": "myapp.monitoring.redact_task_data",
}
```

Run `python manage.py migrate` to create the panel permission, then grant it to
the appropriate users or groups in Django Admin. It controls both navigation and
every panel endpoint; staff users without it receive HTTP 403. A permission from
your own application can be used instead.

The optional redactor receives text and keyword metadata. For example:

```python
def redact_task_data(text, *, field, queue, task_name):
    if queue == "payments":
        return "[redacted]"
    return text
```

It is applied to `args`, `kwargs`, `result`, `error`, and `traceback` before panel
storage and display, including historical attempts and custom-backend display.
Text is redacted before length limits are applied. `task_name` can be an empty
string for a result lookup without task metadata. The hook can also be configured
as a callable directly. It must return text and be idempotent: stored text can
pass through it again during display. A failing hook hides the affected field as
`[redacted]` and logs metadata without the payload or hook exception.

Changing the policy does not rewrite existing database records, but the policy
is applied when displaying them. Application results remain available unchanged.
The hook covers panel data; configure application and worker logging separately.

## Optional execution history

Queue inspection does not need history tables. To track executions, add
`dj_huey_panel.history` to `INSTALLED_APPS`, then enable tracking:

```python
DJ_HUEY_PANEL_SETTINGS = {
    "TRACK_TASKS": True,
    # Persist bounded representations of arguments, return values and tracebacks:
    "HISTORY_STORE_PAYLOADS": True,
}
```

```sh
python manage.py migrate
```

Restart web processes and consumers after enabling history. Both register signal
handlers during Django startup. History starts when tracking is enabled; it
cannot reconstruct previous executions. Task identity includes the queue alias.
Each execution has an attempt record, so a retry retains its earlier failures.
Tasks returning `None` and tasks with result storage disabled can still be tracked.

`HISTORY_STORE_PAYLOADS` defaults to `False`. Statuses, timestamps, attempt counts,
and exception summaries are still recorded. The live queue inspector displays
bounded argument representations regardless of persistent payload settings.

Tracking is best effort. Database errors are logged without interrupting tasks.
Database transaction rollback, abrupt consumer termination, duplicate delivery,
or lost signals can leave missing or stale records. History is operational
telemetry rather than an authoritative task ledger. Application code should
enqueue after transaction commit when appropriate.

Remove old completed records periodically (cleanup is not automatically scheduled):

```sh
python manage.py purge_huey_history --days 7 --dry-run
python manage.py purge_huey_history --days 7 --batch-size 500
```

Records without a completion timestamp are retained for investigation.
Cleanup commits one bounded batch at a time, counts task records rather than
cascaded attempts, and rechecks eligibility under row locks. A task that resumes
while cleanup is selecting records is retained. Use `--verbosity 2` to report
batch progress. `HISTORY_PURGE_BATCH_SIZE` supplies the default batch size.

History list queries load metadata only; arguments, results, errors, and tracebacks
are loaded on task detail pages. Composite indexes support queue-filtered history
ordered by creation time, with and without status filtering. Run migrations after
upgrading to install these indexes.

### Recording health

When tracking is enabled, the panel shows reported recording failures for the
selected queue. The Queues page also shows the status of every configured queue.
Failures are recorded as a small marker in that queue's storage, independently
of the Django history database. The marker contains only the failure timestamp,
operation, and exception class, and no task payload or exception message. It is
available across web and consumer processes when they use shared queue storage.

A marker remains until explicitly acknowledged, even after recording resumes,
because previous task history may be incomplete. After investigating the server
logs and addressing the problem, acknowledge it with:

```sh
python manage.py clear_huey_history_health --queue default
```

This clears only the queue's marker. Task records and application results are
preserved. A new recording failure creates another marker. No reported failures
does not establish that consumers are running or that every event was recorded.
If queue storage cannot be read, health is shown as unavailable. Publishing the
marker is best effort too; server logs remain necessary if storage is unavailable.
Successful tracking events do not write health markers.

## Configuration

All values are optional in `DJ_HUEY_PANEL_SETTINGS`:

| Setting                  | Default                              | Meaning                                                                    |
| ------------------------ | ------------------------------------ | -------------------------------------------------------------------------- |
| `TRACK_TASKS`            | `False`                              | Enable history; requires the history app                                   |
| `HISTORY_STORE_PAYLOADS` | `False`                              | Persist arguments, results, and tracebacks                                 |
| `INSPECTION_LIMIT`       | `500`                                | Maximum tasks per pending/scheduled snapshot                               |
| `PAYLOAD_MAX_LENGTH`     | `4000`                               | Maximum characters per displayed/persisted payload, plus truncation marker |
| `HISTORY_RETENTION_DAYS` | `7`                                  | Default retention used by the cleanup command                              |
| `HISTORY_PURGE_BATCH_SIZE` | `500`                              | Maximum task records per cleanup transaction                                |
| `BACKEND`                | `dj_huey_panel.backends.HueyBackend` | Presentation backend class                                                 |
| `LOAD_DEFAULT_CSS`       | `True`                               | Include bundled stylesheet                                                 |
| `EXTRA_CSS`              | `[]`                                 | Additional static paths or stylesheet URLs                                 |
| `VIEW_PERMISSION`        | `None`                               | Optional permission required in addition to active staff status             |
| `REDACT_TASK_DATA`       | `None`                               | Callable or callable import path that filters task payload text             |

Snapshots do not dequeue tasks or drain the scheduler. Search and pagination for
pending/scheduled tasks apply only to the bounded snapshot; the page states when
it is truncated. History search and pagination use the database. Counts and
snapshots are separate reads and may change while consumers are running.

Result inspection is nonblocking and preserves retained application results.
Consumed results and tasks that have completed without history may be unavailable.
The panel does not interpret a missing result as proof that a task is pending.
An error result alone is displayed with an `UNKNOWN` status because an earlier
attempt's error can remain available while a retry is running. Enable history
tracking to distinguish recorded terminal failures from retrying tasks.
Configuration uses an allowlist and does not display storage credentials.
Periodic task definitions are shown separately from delayed task instances. Huey
retains schedule predicates, so the panel does not claim to reconstruct cron text.

Queue enumeration and task registry access are isolated in `queues.py` and
`backends.py`, because the integrations do not provide public enumeration APIs.
Support covers Huey `>=2.6,<4`; both Huey 2.6 and 3.x are tested explicitly.

## Development example

```sh
python -m pip install -e '.[dev,redis]'
cd example_project
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
# In separate terminals, from example_project/:
python manage.py djangohuey --queue default
python manage.py djangohuey --queue emails
```

The example uses SQLite for Django and Huey by default. Set `HUEY_REDIS_URL` to
use Redis instead. Visit `/tasks/` for a staff-only task launcher, and
`/admin/dj-huey-panel/` for the panel. Docker Compose provides Redis, the web
server, and both consumers; create a superuser with
`docker compose exec web python manage.py createsuperuser`.

From the repository root:

```sh
python -m pytest
python example_project/manage.py check
python example_project/manage.py makemigrations --check --dry-run
python -m hatch build
python tools/check_wheel.py dist/*.whl
mkdocs build --strict
```

Most tests execute real MemoryHuey tasks without external services. A separate
process smoke test verifies SQLite-backed queue execution and persisted history.
Redis and PostgreSQL integration tests run in a dedicated CI job. To run them
locally with isolated test services:

```sh
python -m pip install -e '.[dev,integration]'
export HUEY_PANEL_TEST_REDIS_URL=redis://localhost:6379/0
export HUEY_PANEL_TEST_POSTGRES_DSN=postgresql://postgres:postgres@localhost:5432/postgres
python -m pytest tests/test_services.py --run-service-tests -v
```

These tests create and drop uniquely named PostgreSQL databases and use unique
Redis queue namespaces. The PostgreSQL test role needs permission to create
databases. Service tests are skipped unless explicitly requested; when requested,
missing or unavailable services fail the run.

Build configuration and dependency extras are defined in `pyproject.toml`.
`python -m hatch build` uses Hatchling to create the wheel and source archive;
install development tools with `python -m pip install -e '.[dev,redis]'`.
Run `python -m twine check --strict dist/*` to validate both distributions before publication.

The wheel check installs the built artifact into two clean virtual environments
outside the checkout: native Huey without `django-huey`, and named queues with
the `django-huey` extra. It verifies migrations, permissions, redaction, Admin
pages, templates, and static files. It downloads dependencies through pip.

Pushes, pull requests, and releases use the same reusable checks workflow. A
release rechecks its exact commit, verifies that its tag matches the wheel
version (an optional `v` prefix is accepted), and publishes the same distributions
that passed Twine and installed-wheel checks. Production publishing remains subject to the
repository's PyPI environment and Trusted Publisher configuration.

The beta GitHub release must be marked as a prerelease. Prereleases run checks
and skip production PyPI publishing and verification; attach the exact artifacts
from the successful TestPyPI rehearsal. Documentation deploys separately from `main` to
[GitHub Pages](https://lanshark.github.io/dj-huey-panel/). A manual TestPyPI
rehearsal workflow verifies publication before the first production upload;
see the [setup and rehearsal guide](docs/releases.md#testpypi-rehearsal).

## License and attribution

This project is derived from work by Yasser Toruno and adapted for Huey by
Scott Sharkey, LANshark Consulting Group, LLC. It is distributed under the
[MIT License](LICENSE), with both the original and adaptation copyright notices retained.

The AI development workflow is adapted from
[agent-copier-template](https://github.com/lanshark/agent-copier-template).
See [third-party notices](THIRD_PARTY_NOTICES.md) for its MIT license and
`docs/development.md` for the workflow and update procedure. Python style uses
this project's existing 120-character Ruff line length.
