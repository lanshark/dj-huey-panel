# Development

## Environment and checks

From the repository root, create and activate a Python 3.12 virtual environment
for the primary supported baseline:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev,redis]' 'Django~=5.2.0' 'huey~=2.6.0'
python -m pytest
ruff check dj_huey_panel tests example_project tools .github/scripts
ruff format --check dj_huey_panel tests example_project tools .github/scripts
python example_project/manage.py check
python example_project/manage.py makemigrations --check --dry-run
python -m hatch build
python -m twine check --strict dist/*
python tools/check_wheel.py dist/*.whl
mkdocs build --strict
```

On Windows, activate with `.venv\Scripts\Activate.ps1` in PowerShell. Build into
an empty output directory, or pass an explicit wheel filename to the wheel check
if `dist/` contains several versions.

For local Git hooks, install `python -m pip install 'pre-commit>=4'`, run
`pre-commit install`, then `pre-commit run --all-files`. Root `CONTRIBUTING.md`
describes the hook scope, issue/PR guidance, Discussions, and maintenance token
setup. The hooks use the same Ruff configuration and two-space YAML convention
as the repository; maintenance Python scripts are included in CI's Ruff checks.
For other supported runtime combinations, select a Python version and dependency
constraints from the [compatibility policy](compatibility.md).

## Run the example

The example defaults to SQLite for Django and Huey, with history and payload
storage enabled. After installing the development dependencies above:

```sh
cd example_project
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

In two other terminals, activate the same environment and run these from
`example_project/`, one per terminal:

```sh
python manage.py djangohuey --queue default
python manage.py djangohuey --queue emails
```

Open `http://127.0.0.1:8000/admin/` and log in. The staff-only launcher at `/tasks/`
creates successful, slow, delayed, failing, retrying, and email-queue tasks.
The retry example deliberately fails all three attempts. The email task returns
a demonstration message; it does not send an email. A periodic task is registered
every five minutes. The panel is at `/admin/dj-huey-panel/`; choose the History
source to see completed tasks.

Set `HUEY_REDIS_URL` in every web and consumer terminal to switch the example
queues to Redis. Docker Compose
provides Redis and the web/consumer processes, with consumers waiting for the web
server's post-migration health check. Redis is the only separate service required.

The Docker example follows the primary Python 3.12 / Django 5.2 / Huey 2.6
baseline, with compatible patch updates. The source example can also run in
the other supported host environments listed below. Dependabot keeps the image
within Python 3.12; changing its interpreter series requires updating the support
policy, CI, and documentation together.

From the repository root:

```sh
docker compose up --build -d
docker compose exec web python manage.py createsuperuser
docker compose logs -f web default_consumer email_consumer
# Stop the example when finished:
docker compose down
```

To check the reference image locally with Podman instead of Docker, run from the
repository root:

```sh
podman build --tag localhost/dj-huey-panel-example:check --file example_project/Dockerfile .
podman run --rm localhost/dj-huey-panel-example:check python --version
podman run --rm localhost/dj-huey-panel-example:check python manage.py check
podman run --rm localhost/dj-huey-panel-example:check python manage.py migrate --noinput
```

These checks use the image's default SQLite settings without external services.

The example is a development application with a fixed example secret and
`DEBUG=True`; configure your own Django application for deployment.

## Checks

Unit tests execute real MemoryHuey tasks. The process test uses isolated SQLite
files to verify signals in separate Django application and consumer processes.
The reusable CI workflow currently runs these Python/Django pairs:

| Python | Django |
| --- | --- |
| 3.12 | 5.2 |
| 3.14 | 5.2 |
| 3.14 | 6.0 |
| 3.14 | 6.1 |

Each pair runs with `huey~=2.6.0` and `huey>=3,<4`. A ninth minimum-version job
uses Python 3.12 / Django 5.2 / Huey 3.0.0. These are
the configured CI combinations; they do not assert coverage of every supported
Python, Django, or Huey version. Service and distribution jobs use Python 3.12;
the service jobs constrain Django to 5.2 and run both Huey majors.
The Python 3.12 / Django 5.2 / Huey 2.6 lane also builds the actual example
container and runs `python --version`, `manage.py check`, and fresh migrations.
Docker or Podman can reproduce that container check locally; ordinary host
tests remain independent of containers.

The baseline is Python 3.12 / Django 5.2 LTS / Huey 2.6. All supported jobs use
the declared Huey range `>=2.6,<4`, with explicit constraints per job so that
Huey 2.6 coverage is retained. The Django 6.0 lane is transitional and should
be reviewed by April 2027. The
[runtime ADR](adr/0004-support-huey-2-and-3.md) records this
policy. Huey 3 installs resolve normally through the supported package constraint.
The [compatibility report](compatibility.md#huey-3-audit) records the Huey 3.5.4
audit, the timeout/rate-limit fixes, and validation of the supported runtime.

## Redis and PostgreSQL integration tests

```sh
python -m pip install -e '.[dev,integration]'
export HUEY_PANEL_TEST_REDIS_URL=redis://localhost:6379/0
export HUEY_PANEL_TEST_POSTGRES_DSN=postgresql://postgres:postgres@localhost:5432/postgres
python -m pytest tests/test_services.py --run-service-tests -v
```

Use isolated test services. The tests create and drop uniquely named PostgreSQL
databases, so the test role needs database creation permission. Redis data uses
unique queue namespaces; the tests never flush the Redis database. Coverage
includes regular and priority Redis queues, scheduling, preserved results, retries,
overlapping executions writing PostgreSQL history from separate consumers,
recording failures visible across processes when history writes fail, and cleanup
retaining a task that resumes while waiting for its PostgreSQL row lock.

Service tests are skipped in a normal test run. With `--run-service-tests`, missing
endpoints or unavailable services fail the run. CI runs them in a dedicated job
with Redis 7 and PostgreSQL 16.

## Packaging with Hatch

Install the development extra as shown above, then build both distributions:

```sh
python -m hatch build
python -m twine check --strict dist/*
```

Hatch uses the `hatchling.build` PEP 517/660 backend declared in pyproject.toml.
Project metadata, runtime dependencies, optional extras, and distribution file
selection live in that file. Install development dependencies with the
`.[dev,redis]` extra shown above; dependency lists are managed through
pyproject.toml extras.

The wheel target includes only `dj_huey_panel`, including its migrations,
templates, and static assets, plus distribution metadata and license notices.
The source target explicitly includes the application, tests, example, tools,
docs, feature records, helper scripts, and project/CI configuration. Hatchling
also respects the repository's ignore rules, excluding local caches, database
files, and previous build outputs. Canonical agent documents are included; use
a Git checkout for agent skill symlinks and Copier updates.

`setup.py`, `requirements.txt`, and `MANIFEST.in` are no longer part of the build.
To use a separate output directory, pass it to Hatch:

```sh
python -m hatch build /tmp/dj-huey-panel-dist
```

Keep source archives independently buildable: verify that a wheel rebuilt from
an extracted archive outside the checkout contains the same application assets,
metadata, entry points, and license notices. See
[ADR 0005](adr/0005-use-hatch-for-packaging.md) for the build-system decision.

## Installed wheel and release checks

`tools/check_wheel.py` creates clean virtual environments outside the repository,
installs the wheel through pip, and checks native Huey without the optional
`django-huey` package and named queues with that extra. It first checks that the
wheel contains only `dj_huey_panel` and distribution metadata. Documentation,
tests, examples, and release tools remain available in the source archive.
It then verifies migrations, permissions, redaction, recording health, history
cleanup, Admin pages, templates, and collected static files.
When testing Huey 3, the smoke script also checks timeout/rate-limit
history, display redaction, and preserved application errors in each integration.
An optional `--django 'Django~=5.2.0'` argument constrains the installed Django
version. `--release-tag v0.1.0b2` also validates the beta artifact's version against a tag.
Use `--huey 'huey~=2.6.0'` or `--huey 'huey>=3,<4'` to select a Huey series.
CI runs both selections against the same built wheel, with normal pip dependency
resolution in native and named integration environments.

Every clean-wheel installation selects normal PyPI explicitly, disables pip
configuration inherited from the host, and avoids the pip cache. Each environment
must pass `pip check` before the application smoke script runs.

After a future authorized production upload, the guarded production verification
job downloads the exact wheel from PyPI and checks its SHA-256 before running the
same native/named checks on both Huey majors. To reproduce that sequence once the
version is on production PyPI:

```sh
python tools/check_testpypi.py dist/*.whl --index pypi --output-dir pypi-dist
python tools/check_wheel.py pypi-dist/*.whl --django 'Django~=5.2.0' --huey 'huey~=2.6.0'
python tools/check_wheel.py pypi-dist/*.whl --django 'Django~=6.1.0' --huey 'huey>=3,<4'
```

The downloader's historical filename is retained; its default index remains
TestPyPI. It downloads this package without dependencies, so subsequent dependency
resolution uses normal PyPI. A missing version or hash mismatch fails the job.
Production verification, including these installs, remains skipped for GitHub
prereleases. No production publication is needed to prepare or unit-test it.

The reusable checks workflow is shared by pushes, pull requests, and releases.
Release jobs check out the exact release commit; publishing downloads the same
distributions that passed all checks, rather than rebuilding them. Distribution
checks run only after the unit and service jobs pass.

## Build the documentation

```sh
mkdocs serve
mkdocs build --strict
```

`mkdocs serve` previews the documentation locally. Strict builds validate the
MkDocs configuration and documentation links. Include every new page in
`mkdocs.yml` and compare examples against the implementation when settings or
behavior change.

## AI development workflow

The repository adopts
[agent-copier-template](https://github.com/lanshark/agent-copier-template)
release `2026.11.30.01`. Read root `AGENTS.md` and the
[shared workflow](ai/workflow.md) before implementation. The
[architecture](architecture.md) and [vision](vision.md) are bootstrap drafts of
the existing package, with open questions for maintainer review. The
[Python guide](ai/standards/python.md) uses **120 characters**, matching Ruff.

`features/ai-driven-development/` records the adoption and its ADR. Document other
features when first touched. To scaffold one from a Git checkout:

```sh
scripts/new-feature.sh feature-slug
```

Fill in the new feature's requirements and skill guidance, then record modifying
prompts and verification in its append-only history. Codex and Claude Code find
the same canonical feature/skill documents through `.agents/skills/` and
`.claude/skills/`. Windows checkouts need symlink support (Developer Mode and
`git config core.symlinks true`). Use a Git checkout for Copier updates and agent
skill development; the source archive includes the canonical documents/scripts.

Copier 9.4+ is a development tool, not a package runtime dependency. The separate
answers file records the source, version, line length, and validation commands.
From a clean Git working tree, review template updates with:

```sh
copier update -a .copier-answers.agents.yml --data python_line_length=120
```

The template owns `docs/ai/`, feature scaffolds, helper scripts, and skill links;
project-specific rules belong in `AGENTS.md`. Project-owned vision, architecture,
agent entry documents, and adoption feature documents are retained on updates.
The one local workflow adaptation changes the sample task-ADR filename to use
Huey terminology; retain that project wording when reviewing updates.

Root `AGENTS.md` also retains the project's two-space YAML convention and treats
an explicit implementation request as authorization for the necessary reversible
work. The generated workflow uses autonomous mode; commits, pushes, publication,
and repository changes still require an explicit user request. No third-party
agent plugin is enabled by this template adoption. Template attribution and the
MIT notice are in root `THIRD_PARTY_NOTICES.md`.

## Release setup and procedure

The current candidate is **0.1.0 beta 2**, package version `0.1.0b2`, tag
`v0.1.0b2`. Its authorized channels are TestPyPI and a GitHub prerelease.
Production PyPI is excluded. GitHub's `pypi` tag restriction/reviewer and the
matching PyPI pending publisher were verified on 2026-12-13; those settings remain
unused for this beta. See the [release specification](releases.md).

Build the beta using `python -m hatch build`, then check it explicitly:

```sh
python -m twine check --strict dist/*
python tools/check_wheel.py dist/dj_huey_panel-0.1.0b2-py3-none-any.whl \
  --release-tag v0.1.0b2 --django 'Django~=5.2.0' --huey 'huey~=2.6.0'
python tools/check_wheel.py dist/dj_huey_panel-0.1.0b2-py3-none-any.whl \
  --release-tag v0.1.0b2 --django 'Django~=6.1.0' --huey 'huey>=3,<4'
```

Install the wheel in a representative Django application and verify queue
configuration, permissions, redaction, and enabled history tracking. Commit and
push the intended release revision when authorized, wait for CI to pass, then
publish its matching GitHub prerelease. The workflow rechecks the release
revision, validates the tag against the wheel version, uploads checked files as
`release-dists`. GitHub prereleases skip production publishing and verification.
Use the manual TestPyPI workflow first, then attach its exact checked distributions
to the matching GitHub prerelease at the exact rehearsed commit. Only separately
authorized non-prerelease releases can upload to production PyPI after approval.

Both publishing workflows explicitly enable PyPI publish attestations. Separate
read-only jobs verify the published wheel and source archive against the checked
artifacts, including their signatures, hashes, and expected publisher. Install
the development extra for the verifier, then check a release locally:

```sh
python tools/check_attestations.py dist/* --index testpypi \
  --repository lanshark/dj-huey-panel --workflow testpypi.yml --environment testpypi
```

For production PyPI, use `--index pypi --workflow python-publish.yml --environment pypi`.
Supply the exact files that were published; a newly built archive with changed
contents must fail verification against an older upload. Network access is
required for the index and Sigstore trust data. The script accepts both the wheel
and source archive for one project/version. It retries transient index visibility
errors but fails invalid attestations or files. See
[publish attestations](releases.md#publish-attestations) for the expected identities
and the distinction from SLSA build provenance.

Documentation is deployed separately by `.github/workflows/docs.yml` from `main`
through Pages artifacts and the `github-pages` environment. The Pages source is
configured as **GitHub Actions**, and the environment allows only `main`; its
first deployment for `6de6b19` passed. See
[Pages setup](releases.md#repository-and-documentation). It runs on relevant pushes
or manual dispatch from `main`, so updating documentation requires no package
release. Its deployment status is independent of PyPI publication.

TestPyPI rehearsals use `.github/workflows/testpypi.yml`, manual dispatch from
`main`, and the separate `testpypi` environment. The Trusted Publisher was verified
by the successful `0.1.0b1` rehearsal. Its fields and dispatch command are in the
[rehearsal guide](releases.md#testpypi-rehearsal). The workflow publishes only
checked artifacts and verifies the downloaded wheel's hash before smoke testing.
