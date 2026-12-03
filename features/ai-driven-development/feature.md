# Feature: AI-Driven Development Workflow

## Purpose

Establish a document-first workflow for developing Django Huey Panel with AI coding
agents. The workflow makes prompts, intent, architecture, feature behavior, and
implementation rationale traceable before code changes are made.

## Status

Accepted

## Requirements

- `docs/ai/workflow.md` defines how agents work in this repository, including the
  document-first workflow, source-of-truth order, and when to ask. It is maintained by
  agent-copier-template via `copier update`.
- `AGENTS.md` holds project-specific agent instructions and points to
  `docs/ai/workflow.md`.
- `CLAUDE.md` imports `AGENTS.md` and `docs/ai/workflow.md` for Claude Code.
- `docs/vision.md` and `docs/architecture.md` describe product intent and architecture.
- Feature documents live under `features/<feature-slug>/`, each with `feature.md`,
  `SKILL.md`, `history.md`, and `adr/`.
- `docs/adr/` holds project-wide ADRs; a feature's `adr/` holds feature-scoped ADRs.
- Each feature is discoverable as a skill through symlinks in
  `.agents/skills/` and `.claude/skills/`.
- Every prompt that modifies code or shipped behavior is recorded in the feature's
  `history.md` before implementation.
- Existing code is documented when first touched rather than backfilled.
- Copier records the source release and `python_line_length=120`, matching the
  existing Ruff configuration. Updates must preserve that setting.
- The project uses autonomous execution within an explicit user request; root
  `AGENTS.md` explains authorization and overrides the template's extra approval
  cycle and generic YAML indentation rule.
- Existing user documentation and application behavior remain intact. Vision and
  architecture are bootstrapped as drafts from observed behavior.
- Keep current planning documents aligned with verified repository, CI, and
  release milestones. Separate completed work from unresolved release decisions,
  and preserve dated historical records.

## Acceptance Criteria

- The repository has `AGENTS.md`, `docs/ai/workflow.md`, `docs/vision.md`, and
  `docs/architecture.md`.
- `features/_template/` contains `feature.md`, `SKILL.md`, `history.md`, and
  `adr/template.md`.
- `scripts/new-feature.sh <slug>` creates a feature folder and its skill symlinks.
- The documents state when the agent should ask the user for clarification.
- Both agent skill paths resolve to the canonical feature/bootstrap documents.
- Scripts pass shell syntax and functional checks in an isolated directory.
- The strict MkDocs build includes the contributor-facing workflow pages.
- Workflow assets and attribution are retained in the source distribution, while
  wheels remain restricted to the app and distribution metadata.
- Planning documents link dated CI evidence and identify remaining release work
  without describing completed pushes as pending.

## Constraints

- Do not invent product scope, data models, or integrations before requirements justify
  them.
- Keep conventions easy to follow for short prompts.
- Keep feature-specific instructions close to each feature.
- Change generic workflow rules upstream in agent-copier-template, not in
  `docs/ai/workflow.md`; project-specific rules go in `AGENTS.md`.

## Open Questions

- Which existing areas of the code should get feature folders first?
