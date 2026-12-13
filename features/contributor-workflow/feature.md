# Feature: Contributor Workflow

## Purpose

Give contributors accurate setup, reporting, style, and maintenance guidance for
Django Huey Panel, with repository-specific issue forms and local checks.

## Status

Accepted

## Requirements

- Describe the reusable Django/Huey package, its beta support policy, native and
  named integrations, optional history, and existing Hatch/pytest/Ruff commands.
- Retain the supplied private security reporting address and use panel-specific
  security scope without inventing response deadlines or supported old branches.
- Link the owned repository, Pages documentation, and enabled GitHub Discussions.
- Align EditorConfig, pre-commit, and yamllint with Python line length 120,
  two-space YAML, and tab-indented Makefile recipes. Preserve managed Copier assets.
- Use Dependabot for PEP 621 Python metadata and the example Dockerfile; let the
  supplied maintenance script/workflow update hook and numeric Action versions.
- Keep the Docker example's Python series at the approved primary baseline;
  allow patch updates while ignoring automatic Python major/minor upgrades.
- Preserve SHA-pinned actions, named channels, local reusable workflows, and Docker
  references. Open maintenance PRs only in the owned repository, using a configured
  repository-scoped automation token with the required workflow-edit permissions.
- Include contribution/security docs and local tooling configurations in source
  archives while preserving the application's wheel boundary.

## Acceptance Criteria

- Issue forms, PR guidance, and documentation contain package-specific paths,
  commands, settings, and private reporting guidance, with valid links/labels.
- Hook configuration validates and works against a disposable copy of the repo.
  YAML checks support MkDocs tags and respect managed Copier formatting.
- Updater regression checks cover numeric version selection, preservation of
  immutable/channel refs, and safe workflow-only updates without network access.
- Actionlint, Ruff, yamllint, strict MkDocs, and relevant packaging checks pass.

## Constraints

- Preserve the maintainer's added files and the existing branch/checkouts.
- Stage, commit, push, create PRs, and merge only with explicit maintainer
  authorization. That authorization was given on 2026-12-03 for this change.
  Other repository settings, labels, and secrets remain outside this work.
- Do not run the live updater against this working tree during validation.

## Open Questions

- The nightly updater needs AUTOUPDATE_PAT configured before it can open PRs.
