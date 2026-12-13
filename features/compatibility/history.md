# Feature History: Runtime Compatibility

This append-only record preserves prompts, implementation summaries, and verification
results. Current normative behavior remains in `feature.md`.

## Prompt and Implementation History

### 2026-12-01 - Adopt the approved runtime matrix

Prompt:

> approved those changes

The approval refers to the preceding recommendation: use Python 3.12, Django 5.2
LTS, and Huey 2.6.0 as the baseline; add Python 3.14 coverage for Django 5.2 and
6.1; retain Django 6.0 temporarily; drop end-of-life versions; and audit Huey 3
before adding other functionality.

Intent:

- Update runtime metadata and CI, reconcile user/contributor docs, validate the
  supported combinations, and record an isolated Huey 3 compatibility audit.

Affected documents:

- `features/compatibility/feature.md`
- `features/compatibility/SKILL.md`
- `docs/adr/0003-support-maintained-runtime-combinations.md`
- `pyproject.toml`, `.github/workflows/checks.yml`, README, and current user docs.

Implementation summary:

- Raised requirements to Python 3.12+, Django 5.2+, and Huey `>=2.6,<3`;
  removed obsolete classifiers, added Django 6.1, and set Ruff's target to
  Python 3.12 while keeping the 120-character line length.
- Expanded CI to four approved pairs and reconciled README, installation,
  development, architecture, vision, and helper examples.
- Added ADR 0003 and a dated compatibility/deployment report.
- Audited Huey 3.5.4 independently of the supported dependency constraint. The
  existing suite passed, but terminal timeout/rate-limit probes left parent
  history `STARTED` with no completion timestamp. Retained `<3` pending a
  separate implementation and validation decision.

Verification:

- All 111 existing tests passed in each supported pair, using Python 3.12.14 or
  3.14.7, Django 5.2.19/6.0.10/6.1.3, and Huey 2.6.0. Eight opt-in service
  tests were skipped in each ordinary run and all eight passed separately on
  the Python 3.12/Django 5.2 baseline with real Redis 7/PostgreSQL 16.
- The Huey 3.5.4 source audit passed the same 111 tests on Python 3.14/Django 6.1.
  Additional task-exception probes exposed unhandled `timeout` and `rate-limited`
  signals; these are audit findings, not supported-runtime regressions.
- Ruff check/format and actionlint passed. Django 6.1 system checks and
  migration-drift detection passed. Distribution verification is recorded below.

## Consolidated Implementation Notes

- Declared install ranges and the selected test matrix serve different purposes;
  newer untested releases are not automatically a compatibility promise.
- Keep the Django 6.0 transitional lane under review by April 2027.
- Do not allow Huey 3 based solely on an existing-suite pass: its new terminal
  events need explicit parent-state handling and regression coverage.

## Consolidated Verification Notes

- Use isolated environments for each Python/Django pair and test unsupported
  dependency majors outside the package's supported resolver constraints.

### 2026-12-01 - Distribution and final consistency checks completed

- Built wheel and source archive with the new requirements. Verified embedded
  metadata/classifiers, minimum versions, Ruff target `py312`, line length 120,
  source compatibility documents, package-only wheel contents, and license notices.
- Clean installs passed for both native Huey and named django-huey on Django
  5.2.19 and 6.1.3, using Python 3.12 and Huey 2.6.0. Each check exercised
  migrations, permissions, redaction, recording health, cleanup, templates, and
  static files outside the source checkout.
- Strict documentation builds and whitespace checks passed. Current docs and
  helper examples no longer advertise the removed runtime baseline.
- Existing user edits were preserved. No runtime task/history code was changed;
  Huey 3 findings are recorded for future work. Nothing was staged, committed,
  pushed, or changed in a remote repository.

### 2026-12-02 - Declare Huey 3 support

Prompt:

> add huey 3 support

Intent:

- Widen the supported runtime boundary to Huey `>=2.6,<4`, retaining Huey 2.6.
- Add explicit Huey 2.6/current 3.x CI coverage, a minimum Huey 3.0 baseline
  check, service checks for both majors, and normally resolved wheel installs.
- Supersede the audit-only policy and reconcile current documents while keeping
  the dated audit findings and fixes as historical evidence.

Implementation summary:

- Widened package requirements to `huey>=2.6,<4` and recorded accepted ADR 0004,
  superseding ADR 0003's audit-only boundary while retaining the approved baseline.
- Expanded CI to the four Python/Django pairs on Huey 2.6 and current 3.x, plus
  a minimum Huey 3.0.0 check (nine unit-test jobs total).
- Made service checks select each Huey major explicitly. Added `--huey` to the
  wheel helper and made release validation check the same artifact on both majors
  with normally resolved native and named integration environments.
- Reconciled support statements, installation selections, current feature rules,
  skill guidance, and documentation navigation. Retained the dated audit findings.

Verification:

- All five Huey 3 unit-test lanes passed 126 tests (four current 3.5.4 lanes and
  minimum 3.0.0). All four retained Huey 2.6 lanes passed 111 tests, skipping the
  15 API-specific regression cases. Opt-in service cases were skipped in unit runs.
- Both majors passed all eight real Redis/PostgreSQL cases on the normal-install
  Python 3.12/Django 5.2.20 baseline.
- All six clean-wheel checks passed: native and named integration for Huey 2.6.0,
  3.5.4, and 3.0.0, with normal dependency resolution and no metadata bypass.
- Actionlint, Ruff check/format, and whitespace checks passed. Documentation,
  metadata, and source distribution contents receive final consistency checks.
- Python line length remains 120. Nothing was staged, committed, pushed, or
  changed in a remote repository.

Final consistency checks:

- Strict documentation build and all 780 rendered local links/anchors passed.
- Rebuilt distributions contain the Huey `<4` requirement, runtime ADR 0004,
  compatibility report, regression tests, wheel helper, and license notices.
- Confirmed nine CI unit-test configurations, both service-job selectors, and
  package-only wheel boundaries. Final whitespace checks passed.

### 2026-12-02 - Resolve the audited Huey 3 history gaps

Prompt:

> continue

Intent:

- Continue from the completed compatibility audit by adding regression coverage
  and fixing timeout/rate-limit history, including retries, disabled results,
  payload policy, cleanup, and recording failures.
- Preserve Huey 2.6 behavior and validate both integrations before any supported
  version-range change. The support-policy question has been presented to the
  maintainer separately while implementation proceeds.

Implementation summary:

- Added explicit `timeout`/`rate-limited` signal handling and `TIMEOUT` /
  `RATE_LIMITED` attempt outcomes. Terminal parents now receive completion
  timestamps; later retry events retain existing parent retry semantics.
- Used optional exception lookup so Huey 2.6 imports remain valid.
- Added the new operations to the metadata-only health marker allowlist.
- Added 15 regression cases and conditional installed-wheel smoke checks for
  both outcomes, preserving application error results and panel redaction.
- Updated the dated audit report while retaining the initial findings and the
  existing `<3` install boundary pending the separate support-policy answer.

Verification:

- All 15 new cases failed before the fix and passed afterward.
- Each Huey 2.6 Python/Django pair passed 111 tests, with the 15 Huey 3 API cases
  skipped. Huey 3.5.4 / Python 3.14 / Django 6.1 passed all 126 tests.
- All eight Redis/PostgreSQL service tests passed with Huey 2.6.0 and 3.5.4.
- Built wheel/source artifacts; candidate native and named wheel smoke checks
  passed outside the checkout, explicitly bypassing the current metadata bound.
  Normal supported wheel checks passed both integrations with Huey 2.6 and
  Django 5.2.20.
- Ruff, formatting, Django system checks, migration-drift checks, and whitespace
  checks passed. No database migration is required for these string statuses.
- No supported dependency bound changed, and nothing was staged, committed,
  pushed, or changed in a remote repository.

### 2026-12-12 - Align the beta example with the supported baseline

Prompt:

> Fix the Python version mismatch and align the example, CI, and support documentation before we release the beta. Make the repository public

Intent before implementation:

- Restore the Docker example to Python 3.12 / Django 5.2 LTS / Huey 2.6 and
  exercise that actual container in the existing primary CI lane.
- Keep the accepted Python 3.12/3.14 and Huey 2.6/3 matrix; prevent Dependabot
  from changing the example's Python series without a support-policy change.
- Work from current origin/main (8613db9) on codex/align-beta-python, preserving
  the old prep-release branch and the newer merged Action updates.
- Docker is not installed locally; validate baseline commands, configuration,
  and documentation locally and record container execution as a CI requirement.

Implementation and verification:

- Restored the reference image to Python 3.12-slim and pinned Django/Huey to
  compatible 5.2/2.6 patch series. The existing host matrix remains unchanged.
- Added actual Docker build, interpreter output, Django check, and fresh migration
  commands to the existing primary CI job. Added root build-context exclusions.
- Baseline Python 3.12.14 / Django 5.2.20 / Huey 2.6.0: 119 tests passed,
  23 skipped (15 Huey 3-only cases and eight opt-in service cases).
- An isolated copy of the example passed system/migration checks, auth/CSRF,
  all six launcher task types through separate consumers, retry attempts,
  history/detail views, preserved results, and static collection.
- Actionlint, Ruff lint/format (including .github/scripts), strict MkDocs,
  pre-commit in a disposable checkout, and git diff checks passed.
- Docker is not installed locally. The container build and new CI step have not
  executed; require successful CI on the eventual release revision.
- No application behavior or version changed. No files were staged, committed,
  or pushed; changes remain on codex/align-beta-python.

Follow-up prompt:

> podman is available locally

Follow-up intent:

- Use rootless Podman to build the same Dockerfile and execute the baseline
  container checks locally. Preserve existing containers and repository settings.
- Add reproducible Podman commands to the development guide and record actual
  results; the new GitHub CI step still requires a future remote run.

Follow-up verification:

- Rootless Podman 4.9.3 built the actual example Dockerfile successfully.
  Runtime versions: Python 3.12.16, Django 5.2.20, Huey 2.6.0, django-huey 1.3.1.
- The first image probe exposed a nested local SQLite file in the build context.
  Changed exclusions to recursive **/ patterns and rebuilt; the image now omits
  Git state, the local virtualenv, example SQLite, and all application .db files.
- Disposable containers passed Django system checks, all fresh database
  migrations, and makemigrations --check --dry-run. No application schema changed.
- Added the clean-context assertion to the primary CI job. Documented Podman
  commands and retained Docker commands for GitHub's runner.
- Actionlint, disposable-copy pre-commit, strict MkDocs, and diff checks passed.
  This closes the local container-validation gap above; remote CI still requires
  an authorized commit/push. Existing user containers were not modified.
