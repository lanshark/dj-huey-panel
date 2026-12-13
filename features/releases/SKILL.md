---
name: releases
description: Use when changing beta versions, release specifications, PyPI publication, GitHub Pages, or deployment environments.
---

# Releases and Documentation Hosting Skill

Read `AGENTS.md`, `docs/ai/workflow.md`, `docs/vision.md`,
`docs/architecture.md`, this feature's `feature.md`, and
`docs/adr/0006-publish-betas-and-deploy-pages-independently.md`.
For TestPyPI, also read `docs/adr/0007-rehearse-main-commits-on-testpypi.md`.

## Implementation

- Record modifying prompts and verification in this feature's append-only history.
- Update intended behavior before implementation; retain accepted ADRs and add
  a new ADR for durable policy changes.
- Keep version metadata, release tags, beta classifiers, and current installation
  examples consistent. Preserve historical version references in prior records.
- Keep documentation deployment independent of package publication, with Pages
  permissions only on the deployment job and `main` as its allowed branch.
- Use tested release artifacts and PyPI Trusted Publishing, not stored API tokens.
- Published GitHub prereleases must skip production publishing. See ADR 0009;
  verify the skip after release creation. Tag the rehearsed commit and attach its
  exact checked distributions, rather than rebuilding artifacts for GitHub.
- Run Twine strict checks alongside Hatch builds before publishing.
- Distinguish configured settings from recommendations and unverified PyPI setup.
- Rehearsals use manual dispatch from `main` and its immutable commit SHA. Keep
  the TestPyPI publishing job outside reusable workflows, with its own environment.
- Download the TestPyPI wheel without dependencies and verify its hash against
  the checked artifact before smoke installation with normal PyPI dependencies.
- Use the same verified-download path with explicit `--index pypi` after future
  production uploads. Exercise native/named integrations on both Huey majors,
  require pip check, and retain the prerelease skip guard and read-only permissions.
- Explicitly enable publish attestations and verify both distributions after
  publication using the public pypi-attestations API. Check the expected publisher,
  actual file hash, signature/transparency proofs, and PyPI publish predicate.
  Compare environment metadata returned by the index; do not describe it as a
  separate signed certificate claim. Keep verification read-only and fail closed.
- GitHub ownership does not imply PyPI ownership. Do not change repository
  visibility or publish packages without explicit authorization.

## Validation

- Run actionlint, strict MkDocs, and diff checks for workflow/docs changes.
- Build distributions, inspect version/classifier/URL metadata, and validate
  native/named clean-wheel installs on both supported Huey majors for version changes.
- Verify live Pages/environment settings after authorized changes; record service
  restrictions without changing the account plan or repository visibility.
