# Feature History: AI-Driven Development Workflow

This append-only record preserves prompts, implementation summaries, and verification
results. Current normative behavior remains in `feature.md`.

## Prompt and Implementation History

### 2026-12-01 - Adopt agent-copier-template

Prompt:

> Applied agent-copier-template to Django Huey Panel to adopt the document-first AI
> development workflow.

Intent:

- Add the shared agent workflow (`docs/ai/workflow.md`), project documents, feature
  template, and skill discovery for Claude Code and Codex.

Affected documents:

- `AGENTS.md`
- `CLAUDE.md`
- `docs/ai/workflow.md`
- `docs/vision.md`
- `docs/architecture.md`
- `docs/adr/template.md`
- `features/_template/`
- `features/ai-driven-development/`

Implementation summary:

- Scaffolded by `copier copy` from agent-copier-template. Answers are recorded in
  `.copier-answers.agents.yml`.

Verification:

- Pending: run the `bootstrap-ai-docs` skill to draft `docs/vision.md` and
  `docs/architecture.md`, and confirm `AGENTS.md` points to `docs/ai/workflow.md`.

## Consolidated Implementation Notes

- Generic workflow rules live in `docs/ai/workflow.md` (managed by
  agent-copier-template); project-specific rules live in `AGENTS.md`.
- New features are scaffolded with `scripts/new-feature.sh <slug>`.

## Consolidated Verification Notes

- None yet.

### 2026-12-01 - Incorporate the workflow into the existing package

Prompt:

> examine the github repository at
> https://github.com/lanshark/agent-copier-template. I want to incorporate that
> into this project. I will want to modify the max line length in python to
> match this repo's standard

Intent:

- Adopt the tagged template with `python_line_length=120`, matching Ruff.
- Preserve the existing application, package workflows, license attribution, and
  in-progress user documentation review.
- Supply executable validation commands, draft the product/architecture overview
  from the existing code, and expose the workflow through both agent skill paths.
- Keep the integration local; do not change repositories or push commits.

Implementation and verification will be appended after the integration checks.

### 2026-12-01 - Integration and bootstrap completed

Implementation summary:

- Rendered `agent-copier-template` release `2026.11.30.01` (source commit
  `6499548506d475cd2df147789e7fb553824e2bd3`) into a temporary directory, then
  installed its new files without overwriting existing project documents.
- Recorded `python_line_length=120`, native test/lint commands, both agents,
  autonomous workflow mode, and no optional third-party agent plugin in the
  separate Copier answers file. Ruff's existing line length was retained.
- Added root project instructions for authorization, two-space YAML, package
  invariants, preservation of user work, and relevant validation commands.
- Bootstrapped vision and architecture as drafts from observed code and tests;
  left future product goals and retroactive project-wide ADRs open for review.
- Installed four agent skill symlinks and executable feature/wiring helpers.
- Kept one local managed-workflow adaptation: the sample task-ADR filename uses
  Huey terminology. An isolated Copier update preserved this local change.
- Added contributor navigation/update instructions and retained the template's
  MIT notice alongside the unchanged original package license.
- Included canonical workflow assets in the source archive. Wheels still contain
  only the app and distribution metadata, including license notices.

Verification:

- Ruff checks and format checks passed for application, tests, example, and tools.
- Both shell scripts passed syntax checks. Isolated functional checks verified
  feature scaffolding, agent links, idempotent wiring, duplicate protection, and
  invalid-slug rejection.
- An actual `copier update` in a clean disposable Git repository refreshed a
  validation answer while preserving line length 120, project-owned documents,
  agent links, and the local task-ADR wording.
- `mkdocs build --strict` passed with the new contributor pages.
- Built wheel and source archive successfully; inspected source workflow assets,
  wheel boundaries, and both license notices.
- Clean-wheel smoke checks passed for native Huey and named `django-huey` with
  Django 5.2, including migrations, permissions, redaction, recording health,
  cleanup, templates, and static files.
- No application code, test implementation, example, or CI workflow changed.
  Existing documentation edits were retained. Nothing was staged, committed,
  pushed, or changed in a remote repository.

Remaining review items:

- Maintainer review of the draft vision/architecture and their open questions.
- Decisions about additional functionality and recreation of the origin repository.

### 2026-12-01 - Resolve database and Admin site scope

Prompt:

> the history supporting only the django default is sufficient. Support for a
> custom AdminSite is not required.

Intent:

- Confirm that history on Django's `default` database is sufficient.
- Confirm that custom AdminSite integration is outside the required scope.
- Close these two bootstrap questions and record the accepted decisions without
  changing application behavior.

Implementation summary:

- Added accepted project ADRs 0001 (default history database) and 0002 (default
  Admin site), and linked them in the documentation navigation.
- Recorded both scope decisions in vision, architecture, and installation docs.
- Removed those questions from the architecture's open list; consumer heartbeat
  remains an open requirement.

Verification:

- `mkdocs build --strict` and `git diff --check` passed.
- Documentation-only change; no application behavior changed.

### 2026-12-02 - Refresh planning after the approved push

Prompt:

> refresh the planning documents

Intent:

- Replace stale repository-recreation and first-push blockers with verified
  repository, CI, and release status.
- Retain accepted scope and historical records. Keep unselected production and
  release decisions open without expanding application behavior.

Evidence gathered before editing:

- Clean `main` at ab8c00df515fcb32022f52074a1df05077148ad8, pushed to origin.
- GitHub reports `lanshark/dj-huey-panel` is private, with default branch `main`.
- GitHub Actions run 47012780500 passed all 12 jobs for that commit.
- GitHub release listing is empty; publication configuration has not been verified.

Implementation summary:

- Refreshed vision, architecture, compatibility, and release instructions with
  the verified origin, pushed revision, successful CI run, and unreleased status.
- Updated the architecture's repository layout for compatibility and packaging
  feature documents. Removed obsolete repository-recreation/first-push blockers
  from current planning and root agent guidance.
- Listed remaining release scope, representative application/deployment
  validation, publication setup verification, version, and release-policy work.
  Repository visibility remains a maintainer decision; its observed state is
  private. No product scope or runtime policy was changed.
- Updated workflow feature requirements and retained earlier historical entries.

Verification:

- GitHub CLI confirmed private origin/default branch, the successful 12-job run
  for ab8c00d, and an empty GitHub release list.
- `mkdocs build --strict` and `git diff --check` passed. Reviewed current
  documents for stale pending-push/recreation claims and checked linked anchors.
- Documentation-only change; runtime tests were not repeated. No staging,
  commit, push, publication, or repository settings changes were performed.
