# Features and limits

- **Queues:** configured aliases, storage type, pending and scheduled counts.
- **Tasks:** read-only, bounded pending and scheduled snapshots; queue-aware
  detail links; nonblocking result inspection that preserves application results.
- **History:** optional Django tables, search, pagination, status filtering,
  timestamps, results and separate execution attempts across retries.
- **Recording health:** queue-scoped failure reports independent of the history
  database, with explicit acknowledgment after investigation.
- **Periodic tasks:** registered definitions, distinct from delayed task instances.
- **Consumers:** explicitly configured settings. Live process health is unavailable.
- **Configuration:** allowlisted settings without storage credentials.

Snapshots may change during execution. Search and pagination cover the bounded
snapshot, with an explicit truncation message. Already consumed or unstored
results cannot establish a completed task's state. Tracking can capture successful
`None` returns and tasks whose Huey result storage is disabled.
An error result alone is shown with an `UNKNOWN` status: it may belong to an
earlier attempt while a retry is running. History tracking provides recorded
terminal states and separate attempts.

History is best effort, begins when enabled, and can be stale after abrupt
termination or failed database writes. It is not an authoritative delivery ledger.
The panel does not cancel, retry, revoke, dequeue, or purge Huey tasks. History
cleanup deletes only the panel's database records.
Cleanup uses bounded transactions and rechecks resumed tasks under lock. History
list queries load metadata only and use composite indexes; payloads are retrieved
on detail pages. Recording-failure markers remain visible until acknowledged,
and no reported failures does not establish consumer health or complete history.

Huey stores schedule predicates rather than a recoverable cron expression. The
periodic view reports registered definitions without inventing schedule text.
The backend isolates access to private registry enumeration APIs, and supports
Huey 2.5/2.6 rather than claiming Huey 3 compatibility.
