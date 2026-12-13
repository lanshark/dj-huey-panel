# Architecture

## Status

Draft overview, bootstrapped from the implementation and tests on 2026-12-01 and
refreshed for beta preparation. Statements below describe observed behavior and
accepted ADRs; open design questions are listed separately. Revision `8613db9`
on `origin/main` passed all 12 CI jobs. Every beta release revision must pass
its own full CI run, including the reference container checks; see the
[validation record](compatibility.md#remote-ci-validation-on-2026-12-02).

## Architecture Principles

- Code changes are generated from documented feature requirements.
- Decisions with lasting architectural impact belong in ADRs (`docs/adr/` for
  project-wide decisions, `features/<feature-slug>/adr/` for feature-scoped ones).
- Inspection preserves queued tasks and application results.
- Optional history is best effort telemetry; recording failures must not interrupt
  task execution.
- Payload policy applies before persistence and display.

## System Overview

The package is a reusable Django app, distributed as `dj-huey-panel` and imported
as `dj_huey_panel`. It uses Django's default Admin site and resolves existing Huey
instances from an installed integration:

- `django_huey`: named queue aliases and the configured default.
- `huey.contrib.djhuey`: one panel alias, `default`.
- If both integrations are installed, `django_huey` takes precedence.

`queues.py` centralizes queue resolution and installed applications' `tasks.py`
discovery. `backends.py` provides the read-only presentation backend, bounded
snapshots, result lookup, and history queries. Private queue enumeration and Huey
registry APIs are isolated in these modules. `views.py` enforces active-staff
access and any extra permission, applies display redaction, and renders bundled
Admin templates. `admin.py` exposes a navigation entry via an unmanaged
placeholder model. `panel.py` supplies optional Django Control Room discovery.

### Inspection flow

1. Authenticate the request and enforce `VIEW_PERMISSION` when configured.
2. Resolve the selected queue alias and its configured presentation backend.
3. Inspect pending/scheduled tasks without dequeueing; retain at most
   `INSPECTION_LIMIT` entries per snapshot and read one extra to detect truncation.
4. For task details, prefer history when enabled, then snapshots, then a
   nonblocking, preserved result lookup.
5. Apply payload policy before rendering. Task IDs, names, and other metadata are
   outside the payload redactor's scope.

Live snapshots are not consistent transactions across the broker and database.
Registered periodic definitions are distinct from delayed task instances.

### Optional history

`dj_huey_panel.history` is an optional app within the distribution. With
`TRACK_TASKS=True`, the panel's `AppConfig.ready()` registers signal and
post-execute hooks on each configured queue in web and consumer processes.

- `TaskRecord` is unique by `(queue alias, task ID)` and stores the last observed
  state, timing, retries, attempt count, and optional payload text.
- `TaskAttempt` records individual observed execution attempts. Its data is
  deleted with the parent record.
- The tracker uses transactions on Django's default database connection; routing
  history models elsewhere is not a supported tracking setup.
- Tracking is best effort. Rollbacks, lost events, or abrupt process termination
  can leave incomplete rows.
- `payloads.py` applies redaction before truncation and persistence/display;
  original application results are preserved.
- Queue/time and queue/status/time indexes support metadata-only history lists.
  Detail queries load stored payloads and attempts.

Cleanup deletes old records by completion timestamp across aliases in bounded
transactions. It rechecks eligibility under row locks, or a SQLite write lock,
before deletion. Records without completion timestamps are retained.

Recording failures publish one metadata-only marker through the queue's key/value
storage, independently of the history database. Web processes read it without
consuming it. The marker remains until acknowledgment or storage reset; successful
writes do not establish that earlier history was complete. Memory storage is
process-local; shared Redis/SQLite storage can expose markers across processes.

## Runtime, Storage, and Integrations

- Runtime dependencies: Django `>=5.2` and Huey `>=2.6,<4`; Python `>=3.12`.
- Optional named queues: `django-huey>=1.3,<2`.
- Optional Redis client: the `redis` extra. The application supplies queue storage
  configuration; the panel does not provision a broker.
- Django handles Admin/auth/session persistence and optional task history.
- The example uses SQLite for Django and Huey by default, and Redis when
  `HUEY_REDIS_URL` is set. Its consumers run separately.
- The reference container uses Python 3.12 / Django 5.2 / Huey 2.6 with compatible
  patch updates. The primary CI lane builds it and checks Django and migrations;
  other supported combinations retain their host matrix coverage.
- Redis/PostgreSQL service tests exercise shared storage and concurrent recording;
  these services are not required for the base package.
- Django Control Room and Django Debug Toolbar are not runtime dependencies.

## Repository Layout

```text
dj_huey_panel/          Django app, backend, policy, templates, and static files
  history/             Optional models, migrations, tracking, health, commands
tests/                 Unit, process, and opt-in Redis/PostgreSQL tests
example_project/       Development Django app and task launcher
tools/                 Distribution validation and installed-wheel smoke checks
.github/workflows/     Shared checks, push/PR entry point, and release publication
docs/                  User and contributor documentation
  ai/                  Managed workflow, Python guide, and bootstrap skill
  adr/                 Accepted project-wide decisions and ADR template
  architecture.md      This draft
  vision.md            Draft of current scope and open product questions
features/              Feature requirements, skills, histories, and scoped ADRs
  _template/           Scaffold copied by scripts/new-feature.sh
  ai-driven-development/  Workflow adoption feature and ADR 0001
  compatibility/       Runtime policy and Huey 3 history requirements
  packaging/           Hatch build and distribution requirements
  releases/            Beta release and Pages deployment requirements
.agents/skills/        Codex skill symlinks to canonical documents
.claude/skills/        Claude Code skill symlinks to canonical documents
scripts/               Feature scaffolding and agent-document wiring helpers
AGENTS.md              Project-specific instructions
CLAUDE.md              Imports shared agent instructions for Claude Code
.copier-answers.agents.yml  Pinned template provenance and render settings
```

## Development Flow

Read [the AI workflow](ai/workflow.md) and root `AGENTS.md` before changes. Document
features when touched; do not create speculative feature folders for every module.
Record modifying prompts and verification in the relevant feature history.

## Conventions

- Agent working rules and the feature/ADR conventions are defined in
  `docs/ai/workflow.md`; project-specific agent rules in `AGENTS.md`.
- Python uses a 120-character line length, matching Ruff and the Copier answer.
  Ruff checks import ordering and formatting.
- Existing YAML uses two-space indentation, retained by the project-specific
  override in `AGENTS.md`.
- See [Development](development.md) for test, lint, Django, documentation, and build
  commands. Ordinary tests require no external services; service tests are opt-in.
- Wheels contain only the app and distribution metadata; source archives also
  contain development assets. The clean-wheel check validates native and named
  integrations outside the checkout.
- Hatch/Hatchling builds are configured entirely in pyproject.toml, including
  metadata, dependency extras, and explicit wheel/source file selection. Build
  with `python -m hatch build`; see [ADR 0005](adr/0005-use-hatch-for-packaging.md).
- Pushes, PRs, and releases share the checks workflow. Release publication
  validates the exact revision/tag. Prereleases skip production publishing;
  non-prerelease releases can publish the checked files through protected `pypi`. A separate Pages workflow deploys strict MkDocs artifacts from `main`
  through `github-pages`; it is independent of package publication.
- The active origin is the public, maintainer-owned `lanshark/dj-huey-panel`
  repository with default branch `main`.
  The current beta uses `0.1.0b2` / `v0.1.0b2` on TestPyPI and GitHub only; see
  [ADR 0006](adr/0006-publish-betas-and-deploy-pages-independently.md) and the
  [release specification](releases.md) for setup status and remaining work.

## Accepted Scope Decisions

- History uses Django's `default` database alias; non-default history routing is
  outside the supported scope. See [ADR 0001](adr/0001-use-default-database-for-history.md).
- The panel integrates with Django's default `admin.site`; custom AdminSite
  support is not required. See [ADR 0002](adr/0002-use-default-admin-site.md).
- The runtime baseline is Python 3.12 / Django 5.2 LTS / Huey 2.6, with additional
  Python 3.14 coverage for Django 5.2, 6.0, and 6.1 on Huey 2.6 and 3.x. A
  minimum Huey 3.0.0 lane also covers the primary Python/Django baseline. See
  [ADR 0004](adr/0004-support-huey-2-and-3.md).

## Open Architecture Questions

- Which existing decisions should be recorded as retroactive, accepted ADRs?
  Candidates include read-only result preservation, optional best effort history,
  queue-resolution boundaries, and permission/redaction policy.
- Is a consumer heartbeat a future requirement?
