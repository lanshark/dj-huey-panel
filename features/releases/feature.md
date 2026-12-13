# Feature: Releases and Documentation Hosting

## Purpose

Prepare beta package releases and publish documentation from the owned GitHub
repository using distinct deployment environments.

## Status

Accepted

## Requirements

- The first release is the 0.1.0 beta series, starting with the Python package
  version `0.1.0b1` and GitHub tag `v0.1.0b1`, marked as a GitHub prerelease.
- Use beta metadata and explicit beta installation instructions; retain the
  accepted Python/Django/Huey support policy and license attribution.
- The origin is the maintainer-owned public `lanshark/dj-huey-panel` repository.
  The maintainer explicitly authorized public visibility on this alignment task.
- Serve MkDocs at `https://lanshark.github.io/dj-huey-panel/` through GitHub Pages
  Actions artifacts. Deploy documentation from `main` on relevant pushes or a
  manual dispatch from `main`, independently of PyPI publication.
- Keep Pages configured for the public repository and verify live settings
  separately from local workflow/documentation changes.
- Keep PyPI releases using the exact distributions produced by release checks.
- Explicitly enable PyPI publish attestations in both publishing workflows.
  After publication, verify the wheel and source archive against the checked
  files, including uploaded SHA-256, signatures/transparency proofs, the publish
  predicate, and the expected GitHub repository/workflow/environment.
- Run verification in separate read-only jobs, with bounded index-lag retries.
  Invalid signatures, artifacts, or publisher identities must fail verification.
  These publish attestations do not establish SLSA build provenance.
- Separate environments: automatic `github-pages` for `main`, reviewed `pypi`
  for release tags, and `testpypi` for manually dispatched rehearsals from `main`.
  Production PyPI publisher configuration needs separate setup.
- Rehearse the exact dispatched `main` commit through the shared checks workflow,
  upload its checked artifacts only to TestPyPI with OIDC, and verify a matching
  wheel download before clean native/named installation checks on both Huey majors.
- TestPyPI activation requires the maintainer's account and Trusted Publisher:
  owner `lanshark`, repository `dj-huey-panel`, workflow `testpypi.yml`, environment
  `testpypi`. This is separate from production PyPI ownership/publishing.

## Acceptance Criteria

- Hatch builds `0.1.0b1` artifacts with beta metadata and correct project URLs;
  the release tag matches metadata and clean wheel checks still pass.
- Strict MkDocs and actionlint checks pass. The Pages workflow uploads `site/`,
  uses `github-pages`, and limits deployment permissions to its deployment job.
- Pages setup is verified through the API, or a service limitation is documented.
- Documentation records beta publication behavior, Pages visibility/activation,
  recommended environment restrictions, and remaining release prerequisites.
- The TestPyPI workflow is manual, restricted to `main`, and uses the dispatch
  commit SHA throughout. Only the publishing job receives OIDC permission.
- The TestPyPI wheel download matches the checked artifact's SHA-256 before any
  installation; normal PyPI supplies dependencies in clean smoke environments.
- Both indexes have post-publication attestation checks for every checked wheel
  and source archive. Focused tests reject missing/invalid attestations, changed
  bytes, unexpected publishers, and non-publish predicates.

## Constraints

- Preserve all existing working-tree edits and runtime behavior.
- Production PyPI publication and GitHub release creation need separate
  authorization. Public repository visibility is authorized for this task.
- Documentation deployment must not depend on successful PyPI publication.
- A GitHub prerelease flag alone does not encode a Python beta version.

## Open Questions

- Is the PyPI name available to the maintainer, and is its Trusted Publisher set up?

## Verified Release Preparation

- The first complete TestPyPI rehearsal passed all 14 jobs on 2026-12-02 for
  commit `850f40d` and version `0.1.0b1`, including OIDC publication, exact wheel
  hash verification, and four native/named installation checks.
- TestPyPI account/publisher activation is complete. Production PyPI ownership,
  its environment/publisher, and GitHub release publication remain separate work.
