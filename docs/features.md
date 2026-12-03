# Features and limits

## Navigate the panel

The queue selector chooses a configured alias. The default alias comes from
`DJANGO_HUEY["default"]`, falling back to the first configured queue when that
value is absent, or `default` for native Huey integration. Links preserve the
selected alias. The Queues page lists all configured queues.

| Page | Contents |
| --- | --- |
| Overview | Queue configuration, pending/scheduled counts, and registered task names. |
| Queues | Aliases, storage types, counts, recording health when enabled, and queue-detail links. |
| Tasks | Pending, scheduled, or optional history source; task-name/ID search and pagination. History also has a status filter. |
| Task Details | Available identity, state, timestamps, arguments, result, error, traceback, and execution-attempt summaries. |
| Periodic Tasks | Registered periodic definitions and a notice that their schedule is defined by a predicate. |
| Consumers | Allowlisted, explicitly configured consumer settings. It does not list running processes. |
| Configuration | Allowlisted queue and panel settings without queue connection credentials. |

## Live inspection and task lookup

Pending and scheduled lists retain at most `INSPECTION_LIMIT` tasks per source,
reading one extra task to detect truncation, with 50 rows per page. Search
matches task name or ID within that snapshot and
is case-insensitive. History search uses the database across the selected queue,
with the same 50-row page size, newest records first. Its status filter is an
exact match after converting the supplied status to uppercase.

Snapshots may change during execution. Search and pagination cover the bounded
snapshot, with an explicit truncation message. Already consumed or unstored
results cannot establish a completed task's state. Tracking can capture successful
`None` returns and tasks whose Huey result storage is disabled.

Task detail lookup checks history first when tracking is enabled, then bounded
pending and scheduled snapshots, then a retained Huey result. History therefore
can take precedence over newer queue information if its last write failed.
Result inspection is nonblocking and preserves application results, including
stored `None` and other false values. A missing result is not evidence that the
task is pending or failed.

To inspect a known task ID directly, use
`/admin/dj-huey-panel/tasks/TASK_ID/?queue=QUEUE_ALIAS`, replacing the path prefix
if you mounted the panel elsewhere and URL-encoding the alias when needed.
An error result alone is shown with an `UNKNOWN` status: it may belong to an
earlier attempt while a retry is running. History tracking provides recorded
terminal states and separate attempts.

## History and attempts

Tracking records observed events from web and consumer processes. A task record
is identified by its queue alias and task ID. Each observed execution start
increments the attempt count and creates an attempt record. Retrying retains
earlier attempts. The detail template shows each attempt's number, status,
start/completion times, and error summary; argument and traceback fields belong
to the parent task record.

| Recorded state | Meaning |
| --- | --- |
| `PENDING` | Enqueued before the first observed execution. |
| `SCHEDULED` | Scheduled before the first observed execution. |
| `STARTED` | An execution-start event was observed. |
| `RETRY` | A retry was reported or an already attempted task was re-enqueued/scheduled. |
| `SUCCESS` | A completion event was observed. |
| `FAILURE` | An error event was observed with no retries remaining. |
| `TIMEOUT`, `RATE_LIMITED` | Huey 3 outcomes; later retry events can leave the parent `RETRY`. |
| `REVOKED`, `EXPIRED`, `CANCELED`, `LOCKED`, `INTERRUPTED` | The corresponding Huey event was observed; later retry events can change the parent state. |

The parent represents the last observed state. An individual attempt's failure,
cancellation, or lock rejection can coexist with a parent waiting to retry.
Huey 3 also preserves timeout/rate-limit outcomes per attempt. Those events have
dedicated regression coverage; see the [compatibility policy](compatibility.md).
States are not a guarantee that a process is currently running or has stopped.
By default, history stores metadata and error summaries. Argument, keyword
argument, result, and traceback representations require
`HISTORY_STORE_PAYLOADS=True`; they are text, not original Python objects.

History is best effort, begins when enabled, and can be stale after abrupt
termination or failed database writes. It is not an authoritative delivery ledger.
Application transaction rollback, lost signals, and duplicate delivery can also
leave missing or misleading records. Enqueue tasks after transaction commit when
appropriate for your application. The tracker does not reconcile missed events
or backfill old executions.
The panel does not cancel, retry, revoke, dequeue, or purge Huey tasks. History
cleanup deletes only the panel's database records.
Cleanup uses bounded transactions and rechecks resumed tasks under lock. History
list queries load metadata only and use composite indexes; payloads are retrieved
on detail pages. Recording-failure markers remain visible until acknowledged,
and no reported failures does not establish consumer health or complete history.

## Periodic definitions and compatibility

The periodic view reports definitions registered in the selected queue, separately
from delayed task instances. It does not calculate next-run times or reconstruct
cron text from schedule predicates. Definitions in installed applications'
`tasks.py` modules are discovered in the web process; task modules elsewhere
must be imported by your application in both web and consumer processes.

The backend isolates access to private registry enumeration APIs, and supports
Huey 2.6 and 3.x. The runtime baseline is
Python 3.12 and Django 5.2; see the
[compatibility policy](adr/0004-support-huey-2-and-3.md) and
[CI matrix](development.md#checks).
