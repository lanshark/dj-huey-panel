# Project Vision

## Status

Draft product plan, bootstrapped on 2026-12-01 and refreshed for beta preparation.
Current behavior and accepted scope decisions are recorded below; future goals
and acceptance targets remain for the maintainer to decide.

## Current Delivery Status

The active origin is the public
[lanshark/dj-huey-panel repository](https://github.com/lanshark/dj-huey-panel),
with default branch `main`. The Huey conversion, optional history, Huey 2.6/3
support, agent workflow, Hatch packaging, and contributor automation are committed
on `main`. Revision `8613db9` passed all 12 CI jobs in
[run 48686948301](https://github.com/lanshark/dj-huey-panel/actions/runs/48686948301).
Every beta release revision must pass its own full CI run, including the
reference container checks.
Earlier results are preserved in the
[validation record](compatibility.md#remote-ci-validation-on-2026-12-02).

The current candidate is **0.1.0 beta 2**, version `0.1.0b2`, GitHub prerelease
`v0.1.0b2`. This beta targets TestPyPI and GitHub only; production PyPI publication
is excluded. The GitHub `pypi` environment and matching PyPI pending publisher
were verified on 2026-12-13. The earlier `850f40d` / `0.1.0b1` TestPyPI rehearsal
passed all 14 jobs; beta 2 must pass a new rehearsal with Twine and attestation
checks before its exact artifacts are attached to the GitHub prerelease.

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

Confirmed scope decisions:

- Panel history on Django's `default` database alias is sufficient; non-default
  history routing is outside the supported scope.
- Integration with Django's default `admin.site` is sufficient; custom AdminSite
  support is not required.
- The primary runtime baseline is Python 3.12 / Django 5.2 LTS / Huey 2.6, with
  Python 3.14 coverage for Django 5.2, 6.0, and 6.1. Huey 3 is supported alongside
  Huey 2.6, including timeout/rate-limit history and both integration paths.

## Goals and Success Criteria

The existing tests assert read-only queue/result inspection, queue isolation,
optional history, permission enforcement, redaction, and package installability.
These are current engineering checks rather than newly agreed product targets.

## Next Release Work

1. Complete `0.1.0b2` CI and its TestPyPI rehearsal, including strict Twine,
   attestations for both distributions, and native/named installations.
2. Publish GitHub prerelease `v0.1.0b2` from the exact rehearsed revision with its
   exact artifacts; verify production publishing/verification are skipped.
3. Defer other recommendations and production PyPI publication until these checks
   pass and the maintainer chooses the next scope.

## Open Product Questions

- Which additional features, user-facing outcomes, and performance targets define
  the first release?
- Which production deployment environments should receive explicit validation?
- Should future process health or task-management capabilities become product scope?
