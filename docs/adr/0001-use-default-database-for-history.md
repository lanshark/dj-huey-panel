# ADR 0001: Use Django's Default Database for History

## Status

Accepted

## Date

2026-12-01

## Context

The built-in history tracker already uses transactions on Django's default
database connection. That behavior predates this ADR. During review of the
bootstrapped architecture, the maintainer confirmed that support for history
on the default database is sufficient.

## Decision

Support the panel's history models on Django's `default` database alias.
Routing panel history to another database alias is outside the supported scope.
The application may use other databases for unrelated models.

## Consequences

- Keep the existing history transaction behavior and setup instructions.
- Do not add a configurable history database alias or router-aware tracking as
  part of the current work.
- History remains optional; this decision does not make it a prerequisite for
  queue inspection or select a particular database engine.

## Alternatives Considered

- Support configurable aliases and database routers for history: not required by
  the maintainer and would expand transaction and concurrency handling.
