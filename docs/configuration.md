# Configuration

The panel reads existing queue instances. Named queues come from django-huey;
otherwise it uses native Huey's existing `HUEY` instance. When both integrations
are installed, django-huey takes precedence.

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

Enable tracking only with `dj_huey_panel.history` installed and migrated. Payload
persistence is independent of status tracking. Exception summaries are stored
when tracking is enabled; arguments, return values, and tracebacks require
`HISTORY_STORE_PAYLOADS=True`. Representations are bounded by `PAYLOAD_MAX_LENGTH`.
Queue aliases and task IDs in history are limited to 255 characters each.

Use `purge_huey_history --days 7 --dry-run` to preview cleanup, then remove
`--dry-run` to delete old completed records. The retention setting is a command
default; it does not schedule cleanup. Unfinished records are retained.
Use `--batch-size` to override `HISTORY_PURGE_BATCH_SIZE` for a run. Cleanup
commits bounded batches, rechecks records under lock, and preserves tasks that
have resumed. Driver parameter limits can reduce the effective batch size.
`--verbosity 2` prints progress for each batch; dry runs only count eligible rows.

Custom backends take `(queue_alias, huey_instance)` and implement `configuration`,
`consumers`, `summary`, `registered_tasks`, `periodic_tasks`, `get_tasks`, and
`get_task_detail`. Subclass `HueyBackend` to override selected methods while
preserving its return contracts. `get_tasks` returns `TaskListPage` containing a
Django `Page` of task dictionaries; details return `(task_dict_or_none, error)`.
Attempt detail entries are dictionaries too. Display redaction is enforced on
standard payload fields returned by custom backends. Custom history writers can
use `dj_huey_panel.payloads.task_value` before persistence to apply the same policy.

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
class, and UTC timestamp, without task payloads or exception messages. They do
not expire automatically or get cleared by successful writes or history cleanup.

After investigating and resolving an incident, acknowledge its marker with
`python manage.py clear_huey_history_health --queue QUEUE_ALIAS`. The command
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

## Payload redaction

Set `REDACT_TASK_DATA` to a callable or its import path:

```python
def redact_task_data(text, *, field, queue, task_name):
    if queue == "payments":
        return "[redacted]"
    return text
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
