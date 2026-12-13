# Compatibility and Support

## Supported baseline

The first-release baseline is **Python 3.12 / Django 5.2 LTS / Huey 2.6**.
Package requirements are Python `>=3.12`, Django `>=5.2`, and Huey `>=2.6,<4`.
Huey 3 is supported alongside Huey 2.6.
Named queues additionally use `django-huey>=1.3,<2`; native
`huey.contrib.djhuey` does not require that extra.

The reference Docker example uses Python `3.12-slim`, Django `~=5.2.0`, and
Huey `~=2.6.0`, allowing compatible patch updates within that baseline.
Dependabot cannot advance the Python image to another interpreter series;
such changes require a support-policy review with matching CI and documentation.

The supported CI matrix is:

| Python | Django | Huey | Purpose |
| --- | --- | --- | --- |
| 3.12 | 5.2 | 2.6 and current 3.x | Primary baseline, both majors. |
| 3.14 | 5.2 | 2.6 and current 3.x | Newer interpreter with LTS Django. |
| 3.14 | 6.0 | 2.6 and current 3.x | Transitional compatibility; review by April 2027. |
| 3.14 | 6.1 | 2.6 and current 3.x | Current Django coverage. |
| 3.12 | 5.2 | 3.0.0 | Minimum Huey 3 check. |

Jobs install compatible patch versions within the declared ranges. Package
metadata permits more combinations than the selected CI pairs; untested future
Python/Django releases are not a compatibility guarantee. Python versions below
3.12 and Django versions below 5.2 are outside the supported policy.
Use the latest available patch release of each selected series.

The four main pairs each produce two jobs; the pinned minimum check is a ninth
job. Service and installed-wheel jobs also select each Huey major explicitly.
The primary Python 3.12 / Django 5.2 / Huey 2.6 job additionally builds the
example Dockerfile and runs its Python version, Django system check, and fresh
database migrations. This container check does not replace the host matrix.

See [ADR 0004](adr/0004-support-huey-2-and-3.md) for the
maintainer-approved policy and [Development](development.md#checks) for commands.

## Validation recorded on 2026-12-01

The existing suite passed **111 tests per combination**, with eight opt-in
service cases skipped, in these local environments:

| Python | Django | Huey |
| --- | --- | --- |
| 3.12.14 | 5.2.19 | 2.6.0 |
| 3.14.7 | 5.2.19 | 2.6.0 |
| 3.14.7 | 6.0.10 | 2.6.0 |
| 3.14.7 | 6.1.3 | 2.6.0 |

All eight real Redis 7/PostgreSQL 16 integration cases passed separately on the
baseline. These are local results from 2026-12-01; subsequent remote CI validation
is recorded below. The suite covers named queues and a native-integration process check; installed
wheel checks exercise both integrations outside the source checkout.
Those clean-wheel checks passed with both Django 5.2.19 and 6.1.3 on Python 3.12,
using Huey 2.6.0. The built metadata, supported classifiers, source assets, wheel
boundaries, and license notices were also checked.

## Remote CI validation on 2026-12-02

Commit [`ab8c00d`](https://github.com/lanshark/dj-huey-panel/commit/ab8c00df515fcb32022f52074a1df05077148ad8)
is pushed to `main` in the active origin repository.
[GitHub Actions run 47012780500](https://github.com/lanshark/dj-huey-panel/actions/runs/47012780500)
completed successfully with all 12 jobs passing:

- Nine Python/Django/Huey matrix jobs, including the minimum Huey 3.0.0 job.
- Two Redis 7/PostgreSQL 16 service jobs, one for each supported Huey major.
- The distribution job, including strict documentation building, Hatch builds,
  and clean native/named wheel installations on both Huey majors.

These results validate that revision. Later release candidates must pass their
own CI run and representative application validation before publication.

Beta preparation commit `6de6b19` subsequently passed all 12 jobs in
[run 47020943209](https://github.com/lanshark/dj-huey-panel/actions/runs/47020943209).
Its separate Pages deployment also succeeded. This confirms the beta metadata
and initial documentation workflow on GitHub before TestPyPI account activation.

The complete TestPyPI rehearsal for commit `850f40d` and version `0.1.0b1`
passed all 14 jobs in
[run 47023832557](https://github.com/lanshark/dj-huey-panel/actions/runs/47023832557).
After the shared checks, OIDC publication succeeded, the downloaded TestPyPI
wheel matched the checked artifact's SHA-256, and clean native/named installations
passed with Huey 2.6 and 3. This validates the rehearsal publishing path;
production PyPI setup and publication remain pending.

## Deployment environments

- Linux is the validated environment and the CI operating system.
- The local example uses SQLite for Django/history and Huey queue storage.
- Docker Compose demonstrates Python 3.12, Django 5.2, Huey 2.6, Redis 7, and
  separate consumers; the included application uses development settings.
- Service tests exercise Redis queues with PostgreSQL history on Django's
  `default` database alias.
- MemoryHuey is used for unit tests and is process-local.
- Windows and macOS do not have automated coverage in this project.

History on other database aliases and custom AdminSite integration are outside
the required scope. A production hosting target has not been selected.

## Huey 3 audit

Huey **3.5.4** was audited with Python 3.14.7, Django 6.1.3, and django-huey 1.3.1.
At audit time it was excluded by the package's `<3` dependency bound. An audit
environment installed those dependencies independently and imported the source
checkout, bypassing package dependency resolution. That initial check was not a
normally resolved wheel installation.

The existing 111-test suite passed, including the current retry/cancellation
cases. Additional probes initialized the normal test settings and a disposable
history database, then executed tasks raising Huey 3's timeout and non-retrying
rate-limit exceptions:

| Case | Huey events after execution starts | Parent history | Attempt history |
| --- | --- | --- | --- |
| Terminal `TaskTimeout` | `timeout` | Stays `STARTED`, no completion timestamp. | `FAILURE` |
| Terminal `RateLimitExceeded(..., retry=False)` | `rate-limited` | Stays `STARTED`, no completion timestamp. | `FAILURE` |

In the initial audit, the tracker did not handle these new signals. Its
post-execute hook wrote an attempt outcome without finalizing the parent
state/timestamp. No recording-health warning appeared, since no database write
failed. History contradicted the completed execution, and normal retention kept
the rows because their completion timestamps were empty.

**Initial decision: retain `<3`.** The audit identified a need for explicit state
handling and regression coverage, followed by native/named installed-wheel and
real-service validation. It did not claim coverage of every new Huey 3 feature.

## Huey 3 follow-up on 2026-12-02

The tracker now records `TIMEOUT` and `RATE_LIMITED` on the task and attempt, with
completion timestamps for terminal outcomes. When Huey schedules a retry, the
parent remains `RETRY` with no completion timestamp; the earlier attempt keeps
its specific outcome. Optional exception lookup preserves Huey 2.6 imports.

Fifteen new regression cases reproduced the failures before the fix and pass
after it. They cover terminal outcomes, configured and forced retries, disabled
result storage, redaction, retention, and failed recording operations. Health
markers now retain the `timeout` or `rate-limited` operation when a write fails.

The full candidate suite passes 126 tests on Huey 3.5.4 / Python 3.14.7 / Django
6.1.3. Each existing Huey 2.6 pair still passes 111 tests; the 15 new cases skip on
Huey 2.6 because those APIs are absent. Eight real-service cases are opt-in.
All eight Redis 7/PostgreSQL 16 cases passed separately with Huey 2.6.0 and
3.5.4. Candidate wheel checks passed outside the checkout for native and named
integrations, including the new outcome states, timestamps, redaction, and
preserved application errors. Those Huey 3 installations explicitly bypassed
the metadata bound for validation. Normal Huey 2.6 wheel installs also passed
both integrations with Django 5.2.20. Django checks found no schema changes.

The package retained `<3` during this follow-up, pending a separate support
decision. The maintainer subsequently approved Huey 3 support, recorded below.

## Supported Huey 3 declared on 2026-12-02

The maintainer approved Huey 3 support after the tracking fixes and validation.
The package now resolves Huey `>=2.6,<4` normally. Both native and named queue
integrations are covered; this does not add a separate Django Tasks backend
integration or task-management actions.

CI constrains Huey 2.6 and current 3.x separately so the new default dependency
resolution cannot silently remove Huey 2.6 coverage. The installed-wheel helper
accepts `--huey` and runs each version selection in clean native and named
environments, without `--no-deps` or metadata bypasses. The release publishes
the same wheel that passed both selections.

The normal-install Huey 3 matrix passed 126 tests per row, with eight opt-in
service cases skipped in each ordinary run:

| Python | Django | Huey |
| --- | --- | --- |
| 3.12.14 | 5.2.20 | 3.5.4 |
| 3.14.7 | 5.2.20 | 3.5.4 |
| 3.14.7 | 6.0.11 | 3.5.4 |
| 3.14.7 | 6.1.4 | 3.5.4 |
| 3.12.14 | 5.2.20 | 3.0.0 |

The retained Huey 2.6 matrix passed 111 tests per pair against the same updated
Django series (5.2.20, 6.0.11, and 6.1.4); its 15 Huey 3-only cases and eight
service cases skip in ordinary runs. Both normally installed Huey majors passed
all eight Redis/PostgreSQL cases separately on Python 3.12 / Django 5.2.20.

Normal clean-wheel checks passed for native and named integrations with Huey
2.6.0 / Django 5.2.20, Huey 3.5.4 / Django 6.1.4, and the minimum Huey 3.0.0 /
Django 5.2.20. These checks include the new outcome states, redaction, preserved
application errors, migration checks, and packaged templates/static files.

To test supported Huey 3 from a Unix source checkout:

```sh
python -m venv /tmp/huey3-panel-check
/tmp/huey3-panel-check/bin/python -m pip install \
    -e '.[dev,redis]' 'Django~=6.1.0' 'huey>=3,<4'
/tmp/huey3-panel-check/bin/python -m pytest
```

Upstream's [Huey changelog](https://github.com/coleifer/huey/blob/master/CHANGELOG.md)
describes its new events and retry/cancellation changes. The dated audit above
records why the earlier source-level pass needed additional regression coverage.
