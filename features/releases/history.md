# Feature History: Releases and Documentation Hosting

This append-only record preserves prompts, implementation summaries, and
verification results. Current normative behavior remains in `feature.md`.

## Prompt and Implementation History

### 2026-12-02 - Prepare the first beta and configure Pages

Prompt:

> The repository will eventually be public. Can we configure the Github Pages
> for this project? Update the release documentation - for now this is a 0.1.0
> beta release - update the specs accordingly. I own the dj-huey-panel repository
> on github. what do you recommend for github deployment environments?

Intent:

- Encode the first beta as `0.1.0b1` / `v0.1.0b1`, update release specifications
  and documentation, and prepare independent GitHub Actions Pages deployment.
- Configure Pages using the existing private repository when the account's plan
  allows it. Record the planned public visibility without changing it now.
- Recommend `github-pages`, `pypi`, and optional `testpypi` environments; ownership
  of the GitHub repository does not establish ownership of the PyPI name.

Initial evidence:

- Origin is `lanshark/dj-huey-panel`, private, default branch `main`, with admin
  access. No Pages site or deployment environments were configured.
- Earlier planning refresh changes are present and must be preserved.
- The existing release workflow publishes checked artifacts to PyPI and then
  attempts documentation deployment through a `gh-pages` branch.

Implementation summary:

- Added accepted release specifications and ADR 0006. Updated the package to
  `0.1.0b1`, with Beta development status and repository/documentation/issue URLs.
- Added release notes, explicit beta installation commands, the prerelease
  publication checklist, and deployment-environment recommendations. Updated
  existing planning, installation, contributor, and landing-page documentation.
- Added an independent Pages Actions workflow for relevant pushes/manual dispatch
  from `main`, using strict MkDocs, a Pages artifact, and narrowly scoped deploy
  permissions. Removed the release workflow's dependent `gh-pages` deployment.
- Enabled Pages through the GitHub API: Actions source, HTTPS enforcement, and
  public site URL `https://lanshark.github.io/dj-huey-panel/`. The automatically
  created `github-pages` environment uses selected deployment branches; verified
  its sole policy is branch `main`, with no required reviewer. Repository
  visibility remains private.
- The new workflow is local and must be committed/pushed before the first site
  deployment. `pypi` and optional `testpypi` remain recommendations, not newly
  configured environments. PyPI ownership/publishers remain unverified.

Verification:

- Hatch built the beta wheel and source archive. Verified beta version/tag,
  classifier, all project URLs, runtime package files, license metadata, wheel
  boundaries, and source inclusion of release docs/specifications/Pages workflow.
- Four clean-wheel checks passed: native/named integrations on Django 5.2.20 /
  Huey 2.6.0 and Django 6.1.4 / Huey 3.5.4, with release tag `v0.1.0b1`.
  The helper rejected final tag `v0.1.0` for the beta before installation.
- Strict MkDocs build, rendered local-link/anchor and canonical-URL checks,
  actionlint, and `git diff --check` passed.
- GitHub API verified `build_type=workflow`, HTTPS, the public site setting,
  and the sole `main` environment branch policy. No site content was deployed.
- No runtime implementation changed. No full runtime/service suite was repeated;
  clean installed-wheel checks cover the package metadata/version change.
- Earlier planning edits were preserved. No commit, push, package publication,
  release creation, repository visibility change, or PyPI setup was performed.

### 2026-12-02 - Push the beta preparation and set up TestPyPI

Prompt:

> agreed - make it so, including setting up TestPyPI

Approved preceding proposal:

> Commit and push the current beta preparation, verify all 12 CI jobs and the
> first Pages deployment, then add a TestPyPI rehearsal to validate publishing
> and installation before the first real PyPI upload.

Intent:

- Commit/push the prepared work, verify CI and the public documentation site,
  and configure a separate manually dispatched TestPyPI publishing rehearsal.
- Use the dispatched `main` commit as the immutable candidate, reuse package
  checks, publish only their artifacts through OIDC, and verify the downloaded
  wheel hash before clean installation checks.
- Configure the GitHub `testpypi` environment for `main`, with no production
  publisher/release/visibility changes. Account sign-in and the TestPyPI Trusted
  Publisher require the maintainer's authenticated TestPyPI session.

Initial progress:

- Committed/pushed beta preparation as 6de6b19.
- Opened TestPyPI publishing settings; the browser requires account sign-in.
  Completing the reviewable GitHub setup before requesting that manual step.

Implementation summary:

- Added a manual `testpypi.yml` workflow for immutable `main` dispatch commits.
  It reuses all package checks, publishes only `release-dists` to TestPyPI, and
  verifies the exact downloaded wheel before both Huey-major/integration checks.
- Created GitHub environment `testpypi` and verified branch `main` is its sole
  allowed deployment policy, with no required reviewer or stored publishing token.
- Added the download/hash checker and three focused regression cases for correct
  artifacts, modified uploads, and temporary index visibility lag. Dependency
  resolution is disabled for the isolated TestPyPI download.
- Added ADR 0007 and refreshed release/development/planning documentation with
  the configured rehearsal, exact publisher settings, and remaining account step.

Verification before the TestPyPI setup commit:

- Beta preparation `6de6b19` passed all 12 checks in run 47020943209. Its first
  Pages deployment, run 47020942972, succeeded.
- Three release-tool tests passed. Full Ruff lint/format, actionlint, strict
  MkDocs, and diff checks passed.
- TestPyPI account settings require login; no Trusted Publisher was changed or
  upload attempted without an authenticated account. The remaining manual step
  is documented with owner/repository/workflow/environment fields.

### 2026-12-02 - Complete the TestPyPI rehearsal

Prompt:

> ready to continue

Intent:

- Resume the approved rehearsal after the maintainer's account setup. Verify
  OIDC publishing and the downloaded artifact/installations before recording the
  TestPyPI prerequisite as complete.

Verification:

- Dispatched run 47023832557 from `main` at immutable commit
  850f40d3aa36a1a6ff60fb84e1910927dfd9fbb6.
- All 14 jobs passed: nine runtime combinations, two real-service jobs, distribution
  checks, TestPyPI publishing, and post-publication verification.
- TestPyPI accepted `0.1.0b1` through the configured OIDC publisher. The downloaded
  wheel matched the checked artifact's SHA-256, and all four native/named smoke
  installations passed on Huey 2.6 and 3.
- The in-app browser still showed a login form; OIDC success directly confirmed
  the publisher configured through the maintainer's account. No browser
  authentication or publisher-permission changes were needed.

Follow-up:

- Refresh current release/planning docs to record the successful rehearsal and
  remove the completed TestPyPI activation prerequisite. Keep real PyPI setup,
  GitHub release creation, and repository visibility changes pending.

Documentation verification:

- Refreshed release, contributor, compatibility, vision, and feature status with
  the successful run and closed the TestPyPI activation question.
- Public TestPyPI metadata confirms both wheel and source archive for `0.1.0b1`.
- Strict MkDocs and `git diff --check` passed. Runtime/package implementation,
  README, and version metadata are unchanged by this verification record.
