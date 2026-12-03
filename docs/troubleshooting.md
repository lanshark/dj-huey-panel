# Troubleshooting

Run commands below using your project's environment and `manage.py`. For a fresh
setup, start with [Installation](installation.md).

## Panel entry missing or URL returns 404

Check that `dj_huey_panel` is in `INSTALLED_APPS`, and that the panel URL include
appears before `path("admin/", admin.site.urls)`. The panel uses Django's default
Admin site. Log in as an active staff user; if `VIEW_PERMISSION` is configured,
the user must also have that permission. A denied staff user's Admin navigation
hides the entry, and a direct panel request returns HTTP 403.

Anonymous and nonstaff requests are redirected to Admin login. An unknown queue
alias returns HTTP 404: use a key from `DJANGO_HUEY["queues"]`, or `default` for
native integration, rather than the storage name.

## Configuration errors

```sh
python manage.py check
```

| Check ID | Resolution |
| --- | --- |
| `dj_huey_panel.E001` | Add `dj_huey_panel.history` to `INSTALLED_APPS` when enabling `TRACK_TASKS`. |
| `dj_huey_panel.E002` | Give inspection, payload-length, retention, and purge-batch settings positive integer values. |
| `dj_huey_panel.E003` | Set `VIEW_PERMISSION` to `None` or a nonempty `app_label.codename` string with no whitespace. |
| `dj_huey_panel.E004` | Set `REDACT_TASK_DATA` to `None`, a callable, or an import path resolving to a callable. |

The panel also requires either `django_huey` or `huey.contrib.djhuey` in
`INSTALLED_APPS`. With named queues, configure a nonempty `DJANGO_HUEY["queues"]`
dictionary and make any explicit default match one of its aliases. If both
integrations are installed, the panel uses `django_huey`.

## Queue empty or task not found

An empty snapshot can be normal: a consumer may already have dequeued the task,
or immediate mode may have executed it in the caller. Check the selected queue,
the **Immediate mode** configuration value, and whether the inspection limit was
reached. Search only covers the bounded live snapshot. Delayed tasks can move
from pending to scheduled as the consumer processes them.

Web and consumer processes must use the same queue settings and task imports.
Check Redis URL and storage name, or the absolute SQLite filename. MemoryHuey
data does not cross process boundaries. Ensure installed applications' `tasks.py`
modules define/import the queued task; a task unknown to the web registry can
make snapshot deserialization fail. See server logs for inspection failures.

Completed tasks are found only if the panel has retained history or Huey still
has their result. Application reads may consume results, a result store may
expire them, and `results=False` prevents Huey result storage. A `None` return is
available from Huey only when it was stored. Enabling history records future
executions, including `None` returns and tasks without result storage.

An `UNKNOWN` state with an error does not prove terminal failure: a previous
attempt's error may still be stored while a retry runs. Use recorded history
and attempt summaries to distinguish those events.

## History missing or recording needs attention

Confirm that the history app is installed, `TRACK_TASKS=True`, and migrations
have been applied:

```sh
python manage.py migrate
```

Restart web and consumer processes after enabling tracking. History begins with
new observed events and cannot recover earlier executions. If queues are added
dynamically, register their trackers as described in
[Configuration](configuration.md#history-storage-and-retention).

The recording warning reports the latest published failure for that queue.
Check consumer and web logs for `dj_huey_panel.history.tracking` errors and verify
database connectivity, schema, and write permissions. The marker is stored in
the queue independently of the history database; it remains visible after
database writes recover because earlier history may still be incomplete.

For SQLite lock errors, check concurrent database writers and the configured
database timeout. The tracker and cleanup command acquire SQLite write locks,
but recording remains best effort when a database write cannot complete. The
built-in tracker assumes history models use Django's default database connection.

After investigating and addressing the failure, acknowledge it:

```sh
python manage.py clear_huey_history_health --queue default
```

Use the configured alias for the affected queue. This command clears only its
marker. Health shown as unavailable means the marker could not be read or was
invalid; check queue storage and `dj_huey_panel.history.health` logs. If queue
storage writes also fail, the warning may not be published at all. No reported
failures does not establish that consumers are alive or that history is complete.

## Payload fields empty, truncated, or redacted

History payload storage defaults to off. Enable `HISTORY_STORE_PAYLOADS` for
future argument, result, and traceback text; it does not restore omitted data in
older rows. Error summaries are stored independently. `PAYLOAD_MAX_LENGTH` limits
each field and adds an ellipsis on truncation.

`[redacted]` can be a policy's output or indicate that the redactor failed or
returned a non-string. Check `dj_huey_panel.payloads` logs. The hook must accept
`text` and the keyword arguments `field`, `queue`, and `task_name`, return text,
and remain safe when applied repeatedly. The panel's redactor does not filter
your application's logging or change the original Huey result.

## Styles missing

Keep Django Admin/staticfiles configured and run your deployment's normal
`collectstatic` process. Ensure `LOAD_DEFAULT_CSS` is enabled when using the
bundled styles. Check `EXTRA_CSS` paths against your static files, or verify the
URL for externally hosted stylesheets.

## Cleanup does not delete expected records

`purge_huey_history` deletes by completion timestamp, across all queue aliases.
Preview with `--dry-run` and verify `--days` or `HISTORY_RETENTION_DAYS`. Records
with no completion timestamp are retained, even if stale after a consumer crash.
The command does not remove pending/scheduled Huey tasks, application results,
or recording-health markers. See
[retention settings](configuration.md#history-storage-and-retention) for batching
and lock behavior.
