---
name: compatibility
description: Use when changing supported Python, Django, or Huey versions, compatibility CI, package requirements, or the Huey 3 audit.
---

# Runtime Compatibility Skill

Use this skill when changing runtime compatibility requirements or validation.

## Before Editing Code

1. Read `AGENTS.md`, `docs/ai/workflow.md`, `docs/vision.md`, `docs/architecture.md`,
   and this feature's `feature.md`.
2. Record the user's modifying prompt in this feature's `history.md`.
3. Update requirements and acceptance criteria in `feature.md` before implementation.
4. Add or update ADRs in `adr/` for durable architectural choices.

## Implementation Guidance

- Keep changes scoped to this feature unless an ADR justifies a broader change.
- Follow established project conventions from `docs/architecture.md` and `AGENTS.md`.
- Prefer explicit behavior and testable acceptance criteria.
- Preserve existing user work.
- Keep `pyproject.toml`, `.github/workflows/checks.yml`, README, and current docs
  aligned. Retain the 120-character Python line length and use a Ruff target
  matching the minimum Python version.
- Validate both native and named Huey integrations; preserve non-destructive
  result inspection and retry/cancellation history semantics.
- Audit unsupported major versions in isolated environments without resolving
  their requirements through the package's supported dependency constraint.
- Read `docs/adr/0004-support-huey-2-and-3.md` for the current support policy.
- Keep the Docker example and its Dependabot update rules on the primary
  baseline. A Python-series change needs matching CI and support documentation.
- Validate Dockerfile changes through an actual image build and Django checks
  with Docker or Podman when available; the primary CI lane must exercise the
  container too.

## Validation

- Run the smallest useful validation for the change (see `docs/ai/workflow.md`).
- Record validation results in `history.md`.
- If validation cannot be run, document the reason.

## When to Ask the User

Ask before implementation when product behavior, data contracts, or architectural
choices are ambiguous enough that different reasonable answers would produce different
outcomes.
