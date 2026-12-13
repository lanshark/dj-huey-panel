# ADR 0006: Publish Betas and Deploy Pages Independently

## Status

Accepted; prerelease publishing behavior superseded by [ADR 0009](0009-keep-prereleases-off-production-pypi.md).

## Date

2026-12-02

## Context

The maintainer designated the first release as a 0.1.0 beta, confirmed GitHub
repository ownership and eventual public visibility, and requested Pages setup.
The previous package metadata identified a final `0.1.0`, while documentation
deployment depended on successful PyPI publication and a `gh-pages` branch.

## Decision

- Encode the first beta as `0.1.0b1` and tag `v0.1.0b1`; mark its GitHub release
  as a prerelease. Later betas increment the beta number before a final `0.1.0`.
- Use GitHub Pages Actions artifacts for MkDocs at
  `https://lanshark.github.io/dj-huey-panel/`, deployed from `main` independently
  of the package release workflow.
- Configure Pages for the current repository if its private-repository plan
  supports it. Keep the repository private until separately instructed.
- Retain checked-artifact PyPI publication through the `pypi` environment.
- Recommend separate `github-pages`, `pypi`, and optional `testpypi` environments.
  Document recommended protection rules without implying they are configured.

## Consequences

- Python installers can identify the beta from its package version.
- A published GitHub prerelease still uploads to real PyPI with the release
  workflow; TestPyPI requires a separate workflow and publisher.
- Documentation tracks `main`, so it may describe unreleased changes. Pages
  deployment failure can be fixed independently of package publication.
- Pages documentation is public once deployed, including when supported from a
  private repository. Private-repository Pages and protection rules depend on
  GitHub plan capabilities.

## Alternatives Considered

- Use final `0.1.0` and only the GitHub prerelease flag: Python package metadata
  would not identify it as a beta.
- Keep documentation deployment after PyPI: would prevent documentation-only
  updates and couple unrelated deployment failures.
- Change repository visibility immediately: the maintainer stated eventual
  public visibility, without requesting that change now.

## References

- [Python versioning](https://packaging.python.org/en/latest/discussions/versioning/)
- [Custom Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [GitHub environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
