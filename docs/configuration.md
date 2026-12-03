# Configuration

The panel reads existing queue instances. Named queues come from django-huey;
otherwise it uses native Huey's existing `HUEY` instance. When both integrations
are installed in `INSTALLED_APPS`, django-huey takes precedence. Queue connection
details belong in `DJANGO_HUEY` or `HUEY`, not in the panel settings.

## Settings reference

All panel options are keys in `DJ_HUEY_PANEL_SETTINGS`. Omitted keys retain their
defaults; set them in the Django settings used by web and consumer processes.

```python
DJ_HUEY_PANEL_SETTINGS = {
    "INSPECTION_LIMIT": 500,
    "TRACK_TASKS": False,
    "HISTORY_STORE_PAYLOADS": False,
    "PAYLOAD_MAX_LENGTH": 4000,
    "HISTORY_RETENTION_DAYS": 7,
    "HISTORY_PURGE_BATCH_SIZE": 500,
    "LOAD_DEFAULT_CSS": True,
    "EXTRA_CSS": [],
    "BACKEND": "dj_huey_panel.backends.HueyBackend",
    "VIEW_PERMISSION": None,
    "REDACT_TASK_DATA": None,
}
```

| Setting | Default | Effect |
| --- | --- | --- |
| `INSPECTION_LIMIT` | `500` | Maximum tasks retained from each pending or scheduled snapshot. |
| `TRACK_TASKS` | `False` | Enable built-in history tracking and the History task source; requires the history app. |
| `HISTORY_STORE_PAYLOADS` | `False` | Persist argument, keyword argument, result, and traceback text when tracking is enabled. Error summaries are stored independently. |
| `PAYLOAD_MAX_LENGTH` | `4000` | Maximum characters per displayed or stored payload field, plus an ellipsis when truncated. |
| `HISTORY_RETENTION_DAYS` | `7` | Default age cutoff used by `purge_huey_history`. |
| `HISTORY_PURGE_BATCH_SIZE` | `500` | Maximum parent task records per cleanup transaction; attempts are deleted with their parent. |
| `LOAD_DEFAULT_CSS` | `True` | Include the bundled stylesheet. |
| `EXTRA_CSS` | `[]` | Additional stylesheet paths or URLs, loaded after the bundled stylesheet. |
| `BACKEND` | `"dj_huey_panel.backends.HueyBackend"` | Dotted import path of the presentation backend class. |
| `VIEW_PERMISSION` | `None` | Optional Django permission in addition to active staff status. |
| `REDACT_TASK_DATA` | `None` | Payload text filter, given as a callable or a dotted callable import path. |

`INSPECTION_LIMIT`, `PAYLOAD_MAX_LENGTH`, `HISTORY_RETENTION_DAYS`, and
`HISTORY_PURGE_BATCH_SIZE` must be positive integers; booleans are not accepted
for these settings. `python manage.py check` reports invalid numeric settings,
missing history installation, malformed permissions, and invalid redactor imports.

## History storage and retention

Enable tracking only with `dj_huey_panel.history` installed and migrated. Payload
persistence is independent of status tracking. Exception summaries are stored
when tracking is enabled; arguments, return values, and tracebacks require
`HISTORY_STORE_PAYLOADS=True`. Representations are bounded by `PAYLOAD_MAX_LENGTH`.
Queue aliases and task IDs in history are limited to 255 characters each.
The built-in tracker opens transactions on Django's default database connection;
keep its history models on that database. Routing history writes to a different
database is not a supported tracking configuration.

History identity is `(queue alias, task ID)`. Renaming a queue alias does not
move old records to the new alias. Disabling `TRACK_TASKS` hides built-in history
inspection and stops new writes; it does not delete existing records.

Preview and run cleanup using your project's `manage.py`:

```sh
python manage.py purge_huey_history --days 7 --dry-run
python manage.py purge_huey_history --days 7 --batch-size 500 --verbosity 2
```

Omitting `--days` uses `HISTORY_RETENTION_DAYS`. The command selects records whose
completion timestamp is strictly older than the cutoff calculated at the start
of the run, across all queue aliases. Records with no completion timestamp are
retained. The retention setting does not schedule cleanup: invoke the command
from your own scheduler if automatic retention is needed.
Use `--batch-size` to override `HISTORY_PURGE_BATCH_SIZE` for a run. Cleanup
commits bounded batches and rechecks eligibility under row locks, or a write
lock on SQLite, preserving records that resume before the deletion lock is
acquired. Driver parameter limits can reduce the effective batch size.
`--verbosity 2` prints progress for each batch; dry runs only count eligible rows.

Reported deletion counts include parent task records, excluding cascaded attempt
rows. Cleanup does not delete Huey tasks, application results, or health markers.
The command requires the history app and migrated tables, but can be used after
tracking has been disabled.

If queues are added dynamically after Django startup using `config.include()`,
call `dj_huey_panel.history.tracking.register_tracker(alias, instance)` for each
new queue in every process when history is enabled. Queues included in settings
before startup are registered automatically.

## History performance and recording health

History list dictionaries contain task identity, queue, name, status, ETA, retry
count, attempt count, and timestamps. Payload fields are loaded by detail queries.
Queue/time and queue/status/time composite indexes support list ordering. Run
migrations after upgrading to install them.

Recording failures publish a marker via the queue's key/value storage, so the
history database does not need to be writable for another process to observe
them. The panel reserves `__dj_huey_panel__:history_recording_failure:v1` inside
each queue's storage for this metadata. Markers contain an operation, exception
class, and UTC timestamp, without task payloads or exception messages. A later
failure replaces the marker's metadata. The panel does not expire markers or
clear them after successful writes or history cleanup; storage resets can remove
them.

After investigating and resolving an incident, acknowledge its marker with
`python manage.py clear_huey_history_health --queue QUEUE_ALIAS`. The command
requires the history app to be installed and a configured queue alias. It
does not delete history or application results. Subsequent failures are reported
again. No marker means only that no recording failure has been reported since
acknowledgment or storage reset; it is not a consumer heartbeat or completeness
guarantee. Health is unavailable if storage cannot be read, and marker publishing
is best effort if storage writes also fail. Consult server logs in that case.

The indicator is hidden when tracking is disabled. Memory-backed queues keep
markers within their process; Redis and SQLite queue storage can share them
between web and consumer processes. Successful tracking events incur no marker
writes; the panel reads one marker per displayed queue when tracking is enabled.

## Access

`VIEW_PERMISSION=None` preserves active-staff access. Set it to
`"dj_huey_panel.view_panel"` to require the built-in panel permission, or use an
`app_label.codename` permission defined by your application. Run migrations to
create the panel permission and grant it to users or groups. It controls the Admin
entry and every endpoint; denied staff users receive HTTP 403 before queue access.
Nonstaff users are not granted access by this setting.

For example, in `python manage.py shell`, grant the built-in permission to an
existing staff user (replace `operator` with the username):

```python
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

user = get_user_model().objects.get(username="operator")
permission = Permission.objects.get(
    content_type__app_label="dj_huey_panel", codename="view_panel"
)
user.user_permissions.add(permission)
```

Task names, IDs, queue aliases, timestamps, and status metadata are visible to
users with panel access. The payload redactor does not filter those metadata
fields or configuration values.

## Payload redaction

Set `REDACT_TASK_DATA` to a callable or its import path:

```python
def redact_task_data(text, *, field, queue, task_name):
    if queue == "payments":
        return "[redacted]"
    return text


DJ_HUEY_PANEL_SETTINGS = {
    "REDACT_TASK_DATA": redact_task_data,
}
```

The hook receives text representing a payload, with `field` set to `args`,
`kwargs`, `result`, `error`, or `traceback`. Queue aliases are always available;
`task_name` is empty when only a result is available. It runs before truncation
and before built-in history persistence and panel display. Already stored values
are text too, and may pass through the hook again. Policies must be idempotent
and return text. A hook failure or nontext return value produces `[redacted]`;
its payload and exception message are excluded from the panel's failure log.

Empty, unstored history fields remain empty. Payload storage still requires
`HISTORY_STORE_PAYLOADS=True`; error summaries remain subject to redaction when
that option is false. Changing a policy does not rewrite previous database
records, but display redaction also covers those records. Original Huey results
are preserved. Configure worker and application logging separately.

## Stylesheets

```python
DJ_HUEY_PANEL_SETTINGS = {
    "LOAD_DEFAULT_CSS": True,
    "EXTRA_CSS": ["myapp/css/huey-overrides.css"],
}
```

Paths in `EXTRA_CSS` are resolved through Django's `static()` helper. URLs
beginning with `http://`, `https://`, or `//` are used directly. Extra stylesheets
load in list order after the bundled stylesheet, and are still loaded when
`LOAD_DEFAULT_CSS=False`. Serve local stylesheets through your normal static-file
configuration. The bundled styles use Django Admin theme variables.

## Custom presentation backends

Subclass `HueyBackend` to override selected methods and set `BACKEND` to your
class's dotted import path:

```python
from dj_huey_panel.backends import HueyBackend


class ProjectHueyBackend(HueyBackend):
    def configuration(self):
        return {**super().configuration(), "Environment": "staging"}
```

For a class defined in `myapp/monitoring.py`, configure
`"BACKEND": "myapp.monitoring.ProjectHueyBackend"` in
`DJ_HUEY_PANEL_SETTINGS`.

A backend is constructed with `(queue_alias, huey_instance)`, and must retain
the `name` attribute used by the views. Its methods have these return contracts:

| Method | Return value |
| --- | --- |
| `configuration()` | A display dictionary; the Queues view requires a `"Storage class"` key. |
| `consumers()` | A dictionary of explicitly configured consumer settings. |
| `summary()` | A dictionary with `pending`, `scheduled`, and `error` keys; unavailable counts can be `None`. |
| `registered_tasks()` | An iterable of registered task-name strings. |
| `periodic_tasks()` | An iterable of dictionaries with `name` and `schedule` keys. |
| `get_tasks(source="pending", search="", page=1, status="")` | `TaskListPage(page, truncated=False, error="")`, where `page` is a Django `Page` containing task dictionaries. |
| `get_task_detail(task_id)` | `(task_dict_or_none, error_text)`. |

Task list dictionaries use `id`, `name`, `status`, and optional `eta` and
`attempt_count` fields. Detail dictionaries may also include the standard payload
fields, `retries`, `priority`, timestamps, `status_note`, and `attempts_detail`.
Attempt entries are dictionaries with `number`, `status`, `date_started`,
`date_done`, and `error` for the built-in template. Custom methods must preserve
read-only inspection and avoid exposing credentials in return values.

Display redaction is enforced on standard payload fields, including attempt
dictionaries returned by custom backends. Custom history writers can call
`dj_huey_panel.payloads.task_value` before persistence to apply the same policy.
The backend setting does not replace the built-in history tracker or the
recording-health reader; those continue to use the configured Huey instances.

## Consumer configuration

The Consumers view reads `consumer` values from the queue's Django settings
dictionary. It includes only explicitly set `workers`, `worker_type`, `periodic`,
`scheduler_interval`, `check_worker_health`, and `health_check_interval`. Omitted
defaults, consumer command-line overrides, and live process information are not
reported. If native `HUEY` is an instance rather than a settings dictionary,
there is no consumer configuration dictionary for the view to display.
