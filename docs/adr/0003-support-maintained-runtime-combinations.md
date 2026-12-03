# ADR 0003: Support Maintained Runtime Combinations

## Status

Superseded by [ADR 0004](0004-support-huey-2-and-3.md).

## Date

2026-12-01

## Context

The original conversion retained Python 3.9 and Django 4.2 compatibility. During
support-policy review, the maintainer approved a newer baseline and a focused
matrix, with a separate audit before promising Huey 3 support.

## Decision

- Require Python 3.12+, Django 5.2+, and Huey `>=2.6,<3`.
- Use Python 3.12 / Django 5.2 LTS / Huey 2.6 as the first-release baseline.
- Test Python/Django pairs 3.12/5.2, 3.14/5.2, 3.14/6.0, and 3.14/6.1.
- Retain Django 6.0 while supported; review that lane by April 2027.
- Audit Huey 3 independently. Passing an audit is evidence for a later support
  decision, not an automatic change to the dependency boundary.

## Consequences

- Remove older Python/Django classifiers and raise the install requirements.
- Target Python 3.12 in Ruff while retaining a 120-character line length.
- Python 3.11 is also outside this package's new minimum, despite its upstream
  lifecycle; the baseline is a project scope choice.
- Keep compatibility promises distinct from individual tested pairs. Future
  interpreter/framework releases need validation before adding coverage claims.
- Keep both native Huey and optional `django-huey` integration covered.

## Alternatives Considered

- Keep all original versions indefinitely: increases maintenance of obsolete
  combinations without a stated project requirement.
- Immediately allow Huey 3 based on public API compatibility claims: insufficient
  because the panel also uses private registry APIs and observes execution events.

## References

- [Django supported versions](https://www.djangoproject.com/download/)
- [Python version lifecycle](https://devguide.python.org/versions/)
- [Huey changelog](https://github.com/coleifer/huey/blob/master/CHANGELOG.md)
