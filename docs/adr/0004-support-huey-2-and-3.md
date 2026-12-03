# ADR 0004: Support Huey 2.6 and 3

## Status

Accepted

## Date

2026-12-02

## Context

ADR 0003 retained Huey `<3` until a separate support decision. The audit found
unhandled timeout/rate-limit events; the follow-up fixed them and added 15
regression cases. Source suites, both integrations, and Redis/PostgreSQL checks
passed on Huey 2.6 and the Huey 3.5.4 candidate. The maintainer then explicitly
requested Huey 3 support.

## Decision

- Require Python 3.12+, Django 5.2+, and Huey `>=2.6,<4`.
- Retain Python 3.12 / Django 5.2 LTS / Huey 2.6 as the primary baseline.
- Test each Python/Django pair (3.12/5.2, 3.14/5.2, 3.14/6.0, 3.14/6.1) against
  Huey 2.6 and current 3.x, plus Huey 3.0.0 on the primary Python/Django baseline.
- Exercise real Redis/PostgreSQL services with both majors, and install the
  tested wheel normally with explicit Huey requirements for both integrations.
- Retain the Django 6.0 transition review by April 2027.
- Support the existing native `huey.contrib.djhuey` and named `django_huey`
  integration paths. This decision does not add another task integration API or
  task-management functionality.

## Consequences

- Replace the Huey `<3` restriction with `<4` and remove audit-only support wording.
- Keep the optional exception lookup and Huey 3-specific regression cases so Huey
  2.6 imports and behavior remain compatible.
- Preserve specific timeout/rate-limit attempts, parent retry states, completion
  timestamps, redaction, result preservation, and recording-failure visibility.
- Keep Python line length 120 and Ruff target `py312`.
- Future untested releases are not an automatic compatibility guarantee; validate
  new releases before adding specific coverage claims.

## Alternatives Considered

- Retain audit-only Huey 3 support: rejected by the maintainer's explicit request.
- Drop Huey 2.6: unnecessary and would remove the approved baseline.
- Allow Huey 4 without validation: outside the approved scope.
