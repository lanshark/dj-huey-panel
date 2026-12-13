# Contributing to Django Huey Panel

Django Huey Panel is a reusable Django Admin package for inspecting Huey queues
and recording optional execution history. It supports native
`huey.contrib.djhuey` and named `django-huey` queues. The current release series
is the 0.1.0 beta; see [release preparation](docs/releases.md).

## Before starting

Search existing issues and pull requests. Discuss substantial behavior changes
in [Discussions](https://github.com/lanshark/dj-huey-panel/discussions) before
implementation. Read [README.md](README.md), [AGENTS.md](AGENTS.md), and the
[development guide](docs/development.md). Report vulnerabilities privately as
specified in [SECURITY.md](SECURITY.md).

## Development setup

Use Python 3.12 or newer with a compatible Django version. The primary baseline
is Python 3.12 / Django 5.2 LTS / Huey 2.6. The [compatibility policy](docs/compatibility.md)
records the selected CI combinations, including Huey 3.

```sh
git clone https://github.com/lanshark/dj-huey-panel.git
cd dj-huey-panel
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev,redis]' 'Django~=5.2.0' 'huey~=2.6.0'
python -m pip install 'pre-commit>=4'
pre-commit install
```

On Windows, activate `.venv\Scripts\Activate.ps1` in PowerShell. The repository
is public; fork it to submit a pull request. Docker is optional for ordinary
tests; the example can use SQLite without a broker. See the development guide for
running the example and isolated Redis/PostgreSQL integration tests.

## Making and validating changes

Create a focused branch from `main`. Update the relevant `features/` requirements
and history when changing behavior, and record durable decisions in an ADR.
The shared AI workflow explains the document-first conventions for coding agents.
Keep licenses and attribution intact.

Run the checks relevant to your change from the repository root:

```sh
pre-commit run --all-files
python -m pytest
ruff check dj_huey_panel tests example_project tools .github/scripts
ruff format --check dj_huey_panel tests example_project tools .github/scripts
python example_project/manage.py check
python example_project/manage.py makemigrations --check --dry-run
mkdocs build --strict
python -m hatch build
python -m twine check --strict dist/*
python tools/check_wheel.py dist/dj_huey_panel-0.1.0b2-py3-none-any.whl
```

Use the actual built wheel filename when the version changes. Packaging changes
should also check both Huey majors and integrations; the development guide has
commands with explicit version constraints. Service tests are opt-in and require
isolated Redis/PostgreSQL services. Run migration checks for model changes and
strict documentation builds for documentation changes.

Pre-commit can fix formatting and whitespace in code, documentation, and structured
configuration. Whitespace fixers preserve literal HTML/CSS assets and ignore files.
Review its changes and rerun it.
The hooks use the existing Ruff configuration, check YAML with two-space
indentation, and allow MkDocs' custom YAML tags in a separate syntax-only check.
Generated Copier workflow/scaffold files are excluded from hook rewriting.

## Style and behavior

- Python: four spaces, double quotes, and a 120-character line length, as configured
  in pyproject.toml. YAML/TOML/JSON use two spaces; Makefile recipes use tabs.
- Preserve existing queue instances and application results. Inspection must not
  dequeue tasks or drain schedules.
- Keep history optional and best effort. Tracking errors must not interrupt tasks.
- Apply payload redaction before persistence and display; test queue isolation,
  permissions, and failure/retry behavior when those areas change.
- The supported integration uses Django's default Admin site and `default` history
  database. Discuss changes to these accepted scope decisions before implementation.

## Pull requests

Explain the problem, resulting behavior, and validation. Include migration or
configuration guidance and screenshots for relevant Admin changes. Keep one
concern per PR and use the checklist in the PR template for applicable checks.
Changes to support policy need matching requirements, documentation, and CI.

## Maintenance automation

Dependabot checks PEP 621 dependencies in the root pyproject.toml and the example
Dockerfile weekly. Python image updates stay within the 3.12 baseline; major and
minor interpreter updates require a deliberate support-policy, CI, and docs change.
The nightly maintenance workflow updates root pre-commit hook
revisions and numeric Action tags in `.github/workflows/`; it preserves SHA pins,
named channels such as `release/v1`, and local workflow references.

The workflow needs repository secret `AUTOUPDATE_PAT`: a token restricted to
`lanshark/dj-huey-panel` with Contents, Pull requests, and Workflows read/write
permissions. This permits workflow-file updates and normal CI on its PRs. Without
that secret, the workflow skips updates with an explanatory job summary. This
configuration does not create the secret. Review all automated update PRs before
merging; major Action upgrades can change runtime requirements.

For a manual update, use a clean disposable checkout or review resulting diffs:

```sh
pre-commit autoupdate
python .github/scripts/update_action_pins.py
```

The script uses `GITHUB_TOKEN` when set for GitHub API requests; never put a token
in a committed file or command output. Release publishing uses separate OIDC
workflows, described in [the release guide](docs/releases.md).

## Help and license

Use [Discussions](https://github.com/lanshark/dj-huey-panel/discussions) for usage
questions and ideas, and issues for reproducible bugs and concrete enhancements.
The [documentation](https://lanshark.github.io/dj-huey-panel/) covers installation,
settings, history, troubleshooting, and current limits.

Contributions are licensed under the project's [MIT License](LICENSE). Preserve
both package copyright notices and [third-party attribution](THIRD_PARTY_NOTICES.md).
