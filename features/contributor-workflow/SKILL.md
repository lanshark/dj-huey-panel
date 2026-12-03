---
name: contributor-workflow
description: Use when editing contributor/security guidance, GitHub community templates, EditorConfig, pre-commit, yamllint, or dependency maintenance automation.
---

# Contributor Workflow Skill

Read `AGENTS.md`, the shared AI workflow, `docs/vision.md`,
`docs/architecture.md`, this feature's requirements, and its ADR 0001.

## Implementation

- Record modifying prompts and verification in the append-only history before
  implementation. Keep the package's current commands and support policy aligned.
- Keep Python formatting in pyproject.toml; use 120 characters and two-space YAML.
  Preserve managed Copier formatting rather than rewriting generated assets.
- Check issue-form schema/labels and live support links before assuming services
  such as Discussions or private vulnerability reporting are enabled.
- Preserve the maintainer's reporting address and avoid new security response SLAs.
- Validate mutating pre-commit hooks and action updates in disposable copies.
- Do not loosen SHA pins or replace named action channels with numeric tags.
- Keep maintenance authentication explicit, never print credentials, and do not
  change remote secrets, create PRs, stage, commit, or push without authorization.

## Validation

Use actionlint, Ruff, yamllint, pre-commit configuration/hook checks, focused
updater tests, strict MkDocs, and source archive inspection as appropriate.
