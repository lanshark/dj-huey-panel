# ADR 0009: Keep Prereleases off Production PyPI

## Status

Accepted; supersedes ADR 0006's prerelease publishing behavior.

## Date

2026-12-13

## Context

The maintainer authorized a fresh 0.1.0b2 TestPyPI rehearsal and GitHub prerelease,
explicitly excluding production PyPI. Previously every published GitHub release,
including prereleases, could upload to production after checks and approval.

## Decision

- Published GitHub prereleases run shared checks and tag/version validation,
  but their production publishing and verification jobs are skipped.
- Production publishing remains available only for non-prerelease GitHub releases
  through the protected pypi environment and requires separate authorization.
- Manually rehearse the exact main revision on TestPyPI. After it passes, tag that
  revision and attach the exact checked distributions to the GitHub prerelease.
- Run Twine strict checks on the wheel and source archive in shared CI before
  making either artifact available to any publishing job.
- Retain the independent Pages deployment and other decisions from ADR 0006.

## Consequences

- A GitHub beta prerelease does not create or upload to the production PyPI project.
- TestPyPI remains a manual, versioned rehearsal with attestations and installation
  checks. Existing uploaded files cannot be replaced; the new candidate is b2.
- The configured production pending publisher stays unused for this beta.
- Verify the release's prerelease flag and skipped production jobs after creation.

## Alternatives Considered

- Rely on the required reviewer to block production: would leave a pending upload
  job for a beta that must not publish to production.
- Disable all release checks: would lose useful validation of the released tag.

## References

- [ADR 0006](0006-publish-betas-and-deploy-pages-independently.md)
- [GitHub release events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#release)
