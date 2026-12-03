# ADR 0001: Align Contributor Tooling with the Package

## Status

Accepted

## Date

2026-12-02

## Context

The maintainer supplied contributor documents, community forms, and maintenance
configuration copied from a different project, then supplied its Action updater
and requested Discussions. Django Huey Panel is a Hatch-built package with PEP
621 metadata, existing tests, and project-specific formatting rules.

## Decision

- Reuse the package's existing runtime/support and validation policy in contributor
  guidance; retain private reporting by the supplied maintainer email address.
- Use the existing pyproject Ruff settings and two-space YAML in editor/hooks.
  Treat managed Copier assets as generated inputs; allow MkDocs' Python YAML tags
  in syntax checking without constructing them.
- Limit whitespace fixers to code, documentation, and structured configuration;
  preserve existing literal template/static output and generated ignore files.
- Let Dependabot maintain Python and the example Dockerfile. Keep the supplied
  nightly workflow for pre-commit hooks and numeric GitHub Action tags, avoiding
  competing Action-update PRs from two bots.
- Preserve SHA pins and named channels in the updater. Require AUTOUPDATE_PAT
  with repository-scoped Contents, Pull requests, and Workflows write permissions
  for workflow-edit PRs and normal downstream CI. Skip with a clear job summary
  when the token is absent.
- Include contributor/configuration assets in source archives; keep wheels scoped
  to the app and metadata.

## Consequences

- Public support/PR templates describe the shipped app instead of generated apps.
- Local checks match the repository and can be validated without touching user
  work or staging files in the real checkout.
- The automation token is a separate maintainer setup task; this edit does not
  create credentials, run the updater, or open remote PRs.

## Alternatives Considered

- Keep the copied paths/style: commands and checks would fail in this repository.
- Use two automatic Action updaters: would create overlapping maintenance PRs.
- Use the default job token for workflow-edit PRs: does not provide the required
  workflow-edit/downstream-CI behavior for this maintenance flow.
