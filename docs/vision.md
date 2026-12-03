# Project Vision

## Status

Draft, bootstrapped from the README, user documentation, implementation, and tests
on 2026-12-01. This describes the existing product; future goals and acceptance
targets remain for the maintainer to decide.

## Current Vision

Django Huey Panel lets active Django staff inspect their application's Huey queues
from Django Admin. It resolves existing queues from either `django-huey` or
`huey.contrib.djhuey`, shows pending and scheduled tasks without consuming them,
and optionally records task execution history and separate attempts.

The existing package emphasizes read-only inspection, bounded payload text,
optional permission checks and redaction, and visible recording failures. History
is best effort operational telemetry, not a delivery ledger or process monitor.

## Product Scope

Existing capabilities:

- Named queue selection and the native integration's single `default` alias.
- Pending/scheduled snapshots, task lookup, preserved application results, and
  periodic task definitions.
- Optional Django history tables, attempts, search, status filtering, and cleanup.
- Queue-scoped recording-failure indicators and explicit acknowledgment.
- Django Admin access, an optional extra permission, payload redaction, and styles.
- Optional Django Control Room discovery without requiring that package.

Current limits:

- No task cancellation, manual retry, revocation, queue purge, or live consumer
  heartbeat/process inventory.
- No reconstruction of past executions or reconciliation of missed history events.
- No claim of Huey 3 compatibility.

## Goals and Success Criteria

The existing tests assert read-only queue/result inspection, queue isolation,
optional history, permission enforcement, redaction, and package installability.
These are current engineering checks rather than newly agreed product targets.

Questions for the maintainer:

- Which additional functionality should be delivered before the first push/release?
- Which deployment environments and compatibility combinations are priorities?
- What user-facing outcomes and performance targets define a successful release?

## Open Product Questions

- What should the recreated origin repository's visibility and release policy be?
- Should future process health or task-management capabilities become product scope?
