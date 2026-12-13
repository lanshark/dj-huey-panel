# Feature: Runtime Compatibility

## Purpose

Define an explicit, tested runtime policy for the reusable Django/Huey package.
Keep package metadata, CI, examples, tooling, and user documentation consistent.

## Status

Accepted

## Requirements

- Require Python 3.12+, Django 5.2+, and Huey `>=2.6,<4` for the supported release.
- Use Python 3.12 / Django 5.2 LTS / Huey 2.6 as the primary baseline.
- Keep the Docker example on that baseline with compatible patch updates. Build
  and run its Django system/migration checks in the existing primary CI lane.
- Prevent automated Python major/minor image updates until the support policy,
  CI coverage, and example documentation are deliberately updated together.
- Test Python/Django pairs 3.12/5.2, 3.14/5.2, 3.14/6.0, and 3.14/6.1.
- Retain the Django 6.0 lane while that release remains supported (scheduled
  security support through April 2027); review its removal at that point.
- Remove Python 3.9/3.10 and Django 4.2/5.0/5.1 support promises. A Python 3.12
  baseline also removes Python 3.11 from this package's supported range.
- Validate native and named-queue integrations and existing task/history behavior.
- Test all four pairs on Huey 2.6 and current 3.x, plus Huey 3.0.0 on the primary
  baseline. Verify both majors with real services and normally resolved wheels.

## Acceptance Criteria

- All four supported Python/Django pairs pass with Huey 2.6 and current 3.x;
  the minimum Huey 3.0.0 check also passes.
- Requirements, classifiers, Ruff target, CI, helper examples, and current docs
  agree on the new baseline. Historical records remain append-only.
- Distribution checks and real Redis/PostgreSQL tests pass on the baseline.
- Installed-wheel checks cover both majors and integrations without bypassing
  dependency resolution; CI makes each major an explicit constraint.
- The baseline CI job builds the actual example Dockerfile and checks a fresh
  container; the container's default dependency series match the primary lane.
  Local Git state, virtual environments, and example databases are not baked in.

## Constraints

- Preserve existing user documentation edits, license attribution, and read-only
  queue/result inspection. History stays on Django's default database and Admin
  integration stays on the default site.
- Keep Python line length at 120. Do not push, commit, or recreate repositories.

## Support Decision

- Huey 3 is supported alongside Huey 2.6 under ADR 0004.

## Huey 3 Audit Findings

The initial Huey 3.5.4 audit passed the existing suite on Python 3.14 / Django 6.1, but focused
terminal timeout and rate-limit probes left parent history at `STARTED` with no
completion timestamp while attempts were `FAILURE`. The follow-up below repairs
those outcomes, and ADR 0004 records the subsequent support decision. See
`docs/compatibility.md` for the dated report.

## Follow-up: Timeout and Rate-Limit History

The follow-up repairs the audit findings:

- Record `timeout` as `TIMEOUT` and `rate-limited` as `RATE_LIMITED` for both the
  parent task and its individual attempt.
- Set completion timestamps for terminal outcomes. A later Huey retry event must
  keep the parent `RETRY` with no completion timestamp while preserving the failed
  attempt's more specific outcome.
- Classify exception outcomes without importing Huey 3-only classes on Huey 2.6.
- Preserve result-store behavior and redaction; do not interrupt tasks if history
  writes fail. Recording-failure markers must identify the new operations.
- Make completed timeout/rate-limit rows eligible for existing retention cleanup.
- Preserve this behavior in both supported majors under ADR 0004.
