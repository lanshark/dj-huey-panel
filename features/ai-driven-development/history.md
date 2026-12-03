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
