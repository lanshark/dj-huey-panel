# ADR 0007: Rehearse Main Commits on TestPyPI

## Status

Accepted

## Date

2026-12-02

## Context

The maintainer approved committing/pushing the beta preparation and setting up
a TestPyPI rehearsal before the first real PyPI upload. ADR 0006 recommended a
separate rehearsal environment but left the workflow and candidate selection open.

## Decision

- Add `testpypi.yml` with manual dispatch from `main` only. Use the immutable
  dispatch `github.sha` as the candidate for every checkout/check.
- Call the existing reusable checks workflow, then publish its exact artifacts
  to `https://test.pypi.org/legacy/` through a dedicated OIDC publishing job.
- Restrict the GitHub `testpypi` environment to branch `main`. This permits a
  rehearsal before creating the final release tag; production `pypi` remains
  reserved for releases and their `v*` tags.
- Download the exact wheel version from TestPyPI with dependency resolution
  disabled, compare SHA-256 against the checked artifact, and run clean native/
  named installation checks with dependencies from normal PyPI on both Huey majors.
- Configure the TestPyPI Trusted Publisher separately under the maintainer's
  TestPyPI account, using `testpypi.yml` and environment `testpypi`.

## Consequences

- A rehearsal cannot trigger production publication or create a GitHub release.
- Main-branch commits can be tested without moving/creating a version tag.
- TestPyPI publication is manual and versioned; a previously uploaded version
  cannot be replaced with different artifacts. Bump the beta number before
  rehearsing changed package contents under a new version.
- Account authentication/publisher activation is distinct from repository setup.

## Alternatives Considered

- Automatically upload every push: conflicts with explicit rehearsal intent and
  version uniqueness when several commits share a beta version.
- Rebuild in the publishing job: would upload files different from those checked.
- Mix TestPyPI/PyPI dependency indexes: unnecessary; only the package artifact
  needs TestPyPI, while normal PyPI supplies runtime dependencies.

## References

- [PyPA publishing action](https://github.com/pypa/gh-action-pypi-publish)
- [Trusted Publishers](https://docs.pypi.org/trusted-publishers/using-a-publisher/)
