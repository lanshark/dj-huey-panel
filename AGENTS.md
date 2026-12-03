# AGENTS.md

Instructions for AI coding agents working in Django Huey Panel.

## Required Reading

Before changing code or shipped behavior, read and follow
`docs/ai/workflow.md`. It defines the working principles, the document-first
workflow, the source-of-truth order, and when to ask.
Also follow the style rules in `docs/ai/standards/python.md`.

## Project-Specific Instructions

Keep generic workflow rules in `docs/ai/workflow.md`, which `copier update`
maintains. The project-specific rules below take precedence where they differ.

Subdirectories may add their own `AGENTS.md` with module-specific invariants;
those layer on top of this file.

## Authorization and Scope

- An explicit request to implement a change authorizes the necessary reversible
  work. Explain the intended work, then proceed without another approval cycle.
- Ask when product intent is unclear, a change materially expands the requested
  scope, or an action is destructive. Do not stage, commit, push, publish, or
  alter GitHub repositories unless the user requests it.
- Preserve existing working-tree changes. Keep commits and remote changes within
  the scope of the user's explicit authorization.

## Environment and Style

- Python line length is **120**, matching `[tool.ruff]` in `pyproject.toml` and
  `python_line_length` in `.copier-answers.agents.yml`.
- Preserve the existing two-space YAML indentation. This overrides the generic
  Python guide's YAML indentation rule; do not reformat unrelated YAML files.
- Use an existing project virtual environment when available. `.venv/` is the
  conventional local location; do not add machine-specific environment paths to
  tracked files.
- New code should follow the shared Python guide; do not rewrite existing code
  solely to add annotations or docstrings during an unrelated change.

## Package Invariants

- Resolve the application's existing Huey instances; do not construct competing
  registries. Support native `huey.contrib.djhuey` and named `django_huey` queues.
- Inspection must not dequeue tasks, drain schedules, or consume application
  results. Preserve queue scoping in history and task detail lookups.
- History is optional, best effort telemetry. Tracking failures must not interrupt
  task execution. Keep payload redaction ahead of persistence and display.
- Retain the license and attribution. Use Huey terminology in new documentation;
  the managed workflow's task-ADR example is locally adapted for this project.
- Keep wheels limited to `dj_huey_panel` and distribution metadata. Development
  documentation, examples, and workflow assets belong in the source archive.

## Additional Validation

- Contributor/maintenance changes: run pre-commit and include `.github/scripts`
  with `dj_huey_panel tests example_project tools` in Ruff lint/format checks.
- Docs: `mkdocs build --strict`.
- Django: `python example_project/manage.py check` and
  `python example_project/manage.py makemigrations --check --dry-run`.
- Packaging: `python -m hatch build`, then `python tools/check_wheel.py dist/*.whl`
  using one wheel at a time.
- Service tests are opt-in and require isolated Redis/PostgreSQL services; see
  `docs/development.md` for setup. Run checks relevant to the change.
