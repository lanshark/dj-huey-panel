---
name: packaging
description: Use when changing Hatch/Hatchling build configuration, distribution contents, dependency extras, editable installs, or build and wheel validation tooling.
---

# Hatch Packaging Skill

Use this skill when changing `features/packaging/` requirements or implementation
code for Hatch packaging. Read `docs/adr/0005-use-hatch-for-packaging.md`.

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
- Keep all metadata, dependencies, and file-selection rules in pyproject.toml.
- Retain all application migrations, templates, CSS, licenses, and entry points.
- Validate source-to-wheel rebuilding without access to the checkout, normal
  wheel installation for both Huey majors/integrations, and editable installs.
- Do not add runtime dependencies solely to support the build toolchain.

## Validation

- Run the smallest useful validation for the change (see `docs/ai/workflow.md`).
- Record validation results in `history.md`.
- If validation cannot be run, document the reason.

## When to Ask the User

Ask before implementation when product behavior, data contracts, or architectural
choices are ambiguous enough that different reasonable answers would produce different
outcomes.
