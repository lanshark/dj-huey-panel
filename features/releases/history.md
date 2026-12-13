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

### 2026-12-12 - Make the repository public and align beta documentation

Prompt:

> Fix the Python version mismatch and align the example, CI, and support documentation before we release the beta. Make the repository public

Intent before implementation:

- Apply the explicitly authorized public visibility transition and update
  current repository/release guidance while preserving dated ADRs/history.
- GitHub API verification returned visibility=public and private=false for
  lanshark/dj-huey-panel; Pages and Discussions remain enabled.
- Beta package publication and GitHub release creation are separate work.

Implementation and verification:

- Applied the authorized public visibility change to lanshark/dj-huey-panel.
  GitHub API confirms visibility=public, private=false, default_branch=main,
  has_pages=true, and has_discussions=true.
- Pages API still reports build_type=workflow, HTTPS enforcement, and
  https://lanshark.github.io/dj-huey-panel/. Existing environments and publishing
  configuration were not modified.
- Updated current release, support, contributor, architecture, and vision docs;
  removed the resolved public-visibility question and retained historical ADRs.
- Strict MkDocs and actionlint passed. Version remains 0.1.0b1; no GitHub release,
  TestPyPI upload, production PyPI publication, commit, or push was performed.
- Local changes still need an authorized commit/push and successful remote CI,
  including the new actual-container check, before beta publication.

Follow-up prompt:

> podman is available locally

Follow-up intent:

- Use rootless Podman to build the same Dockerfile and execute the baseline
  container checks locally. Preserve existing containers and repository settings.
- Add reproducible Podman commands to the development guide and record actual
  results; the new GitHub CI step still requires a future remote run.

Follow-up verification:

- The actual container now builds and passes clean-context, system, fresh
  migration, and migration-drift checks with Podman. Local Docker absence is
  no longer a validation blocker. The new GitHub CI step remains unexecuted.
- Strict documentation and hook checks passed after adding the Podman procedure.
- The repository remains public; no further remote changes or package publication
  were performed. Changes remain uncommitted on codex/align-beta-python.

### 2026-12-13 - Commit and merge the beta baseline alignment after CI

Prompt:

> commit these changes, push and create a PR, then merge it once CI passes

Authorized scope:

- Commit the reviewed baseline/container, CI, support, and public-visibility docs
  changes on codex/align-beta-python; push to origin and open a PR to main.
- Merge only after the complete CI workflow passes for the current PR revision,
  preserving repository protections. Keep package publication separate.
- Make the planning-doc CI requirement apply to every beta revision rather than
  leaving an immediately stale statement that these changes are uncommitted.
- Local validation from the preceding record remains applicable: 119 tests,
  isolated example consumers, Podman checks, hooks, docs, and packaging passed.

### 2026-12-13 - Verify publish attestations for issue 5

Prompts:

> examine issue #5, and suggest a resolution

> approved

Approved resolution:

- Explicitly enable PyPA publish attestations for TestPyPI and production PyPI.
- Cryptographically verify both checked distributions after publication, including
  their uploaded hashes and expected GitHub repository/workflow/environment.
- Document the existing TestPyPI evidence and distinguish publish attestations
  from SLSA build provenance. Close issue 5 with verification evidence.
- Keep publication, version changes, commits, and pushes outside this approval.

Intent before implementation:

- Use the public pypi-attestations API as a development-only dependency; keep
  OIDC limited to publishing jobs and verification read-only in separate jobs.
- Require matching checked artifact bytes, valid signatures/transparency proofs,
  the PyPI publish predicate, and the configured publisher; retry index lag only
  for transient HTTP/network errors. Fail invalid provenance without retrying it.
- Preserve the existing native/named installed-wheel smoke checks. Record policy
  in ADR 0008 and add focused failure-path regression tests plus live verification
  of the existing beta, without uploading another artifact.

Implementation and verification:

- Explicitly enabled attestations in both PyPA publishing steps and added
  tools/check_attestations.py. A separate production verification job and the
  existing TestPyPI verification job now check every checked distribution.
- Verification compares downloaded bytes and index hashes with checked artifacts,
  validates signatures/transparency proofs and the publish predicate with the
  public pypi-attestations API, and requires expected publisher metadata.
  The library checks signed repository/workflow claims; environment matching is
  an additional check against index-provided metadata.
- Added the verifier as a dev-only dependency, ADR 0008, MkDocs navigation,
  release/development guidance, and 17 focused failure-path tests.
- Full baseline suite: 136 passed, 23 skipped (Huey 3-only and opt-in service
  cases). Ruff lint/format including .github/scripts, actionlint, strict MkDocs,
  disposable-copy pre-commit, and diff checks passed.
- Live verification downloaded the existing TestPyPI 0.1.0b1 wheel/source and
  verified their bytes, publish signatures, and transparency proofs against
  lanshark/dj-huey-panel / testpypi.yml / testpypi. Real changed signatures,
  changed digests, and forged repository/workflow metadata were rejected.
- Hatch built both distributions; an extracted source archive rebuilt an identical
  wheel outside the checkout. Native/named clean-wheel checks passed on Django
  5.2 / Huey 2.6. The new verifier stays outside the application wheel.
- Posted the evidence and closed issue 5 as completed for the already existing
  publish attestations: https://github.com/lanshark/dj-huey-panel/issues/5#issuecomment-7667703466.
  The GitHub connector lacked write permission, so the authenticated CLI performed
  the authorized comment and closure. API confirms state=closed/reason=completed.
- Changes remain uncommitted on codex/verify-publish-attestations. No package was
  uploaded, version changed, or workflow dispatched; production verification has
  not run. Before another TestPyPI upload of changed artifacts, advance the beta
  version because the existing files cannot be replaced.

### 2026-12-13 - Commit and open the attestation verification PR

Prompt:

> commit the changes and open a PR.

Authorized scope:

- Commit the reviewed attestation workflows, verifier/tests, development extra,
  documentation, feature records, and ADR on codex/verify-publish-attestations.
- Push that feature branch to origin and open a PR targeting main. Merging and
  package publication are outside this request.
- The preceding validation remains applicable: 136 tests passed, live original
  TestPyPI files and tampering checks were verified, and lint/hooks/docs/builds
  and native/named wheel checks passed.

### 2026-12-13 - Prepare beta 2 for TestPyPI and GitHub only

Prompt:

> verify that the github pypi environment is set up, and that the pypi pending publisher is correct. Then prepare 0.1.0b2 and update the release docs, run the testpypi rehearsal, and publish a github prerelease. We will NOT release this to the main pypi repository. add the twine check. We will address the rest after these pass

Follow-up:

> I have signed in to PyPI. Continue.

Verified prerequisites:

- GitHub pypi environment exists, permits only v* tags, requires reviewer
  lanshark, and permits self-review. Existing settings were read, not changed.
- Authenticated PyPI Publishing page shows pending project dj-huey-panel,
  repository lanshark/dj-huey-panel, workflow python-publish.yml, environment pypi.
  No publisher settings were changed and no production upload was authorized.

Intent before implementation:

- Advance current package/docs to 0.1.0b2; preserve historical b1 records/tests.
- Add Twine as a development dependency and strict distribution validation to
  shared CI and contributor commands.
- Supersede the old prerelease-upload policy: published prereleases run checks
  but must skip the production publishing/verification jobs. Add ADR 0009.
- Commit/push via a preparation PR, merge after checks, manually rehearse the
  exact main revision on TestPyPI, then publish v0.1.0b2 as a GitHub prerelease
  with the exact checked artifacts. Verify the production job was skipped.
- Defer other recommendations. No production PyPI publishing or environment
  approval is part of this task.

Local preparation verification:

- Package/current release docs now use 0.1.0b2 and v0.1.0b2. Historical b1
  attestations, rehearsal records, and fixed test fixtures are retained.
- Added Twine to dev dependencies and shared distribution CI; both beta-2
  distributions passed python -m twine check --strict.
- Both production jobs have an explicit !github.event.release.prerelease guard.
  ADR 0009 supersedes the previous beta-to-production behavior. No production
  settings or credentials were changed, and the pending publisher stays unused.
- Baseline suite: 136 passed, 23 skipped. Ruff lint/format, actionlint, strict
  MkDocs, disposable-copy pre-commit, Hatch builds, and source-to-wheel rebuild
  passed. Clean native/named wheel checks passed with Huey 2.6 / Django 5.2
  and Huey 3 / Django 6.1, including v0.1.0b2 tag validation.
- TestPyPI 0.1.0b2 and production PyPI project JSON both returned 404 before
  rehearsal. Remote CI, TestPyPI publishing, and GitHub prerelease verification
  follow after the preparation PR; no package has yet been uploaded in this task.

### 2026-12-13 - Automate production installation smoke tests

Prompt:

> set up the installation-test automation

Intent before implementation:

- Extend the existing published-wheel downloader with an explicit production
  index option, retaining TestPyPI as the default for existing callers.
- After production byte/attestation verification, download the exact production
  wheel without dependencies/cache, enforce its checked SHA-256, then reuse
  check_wheel.py for native/named installs with both supported Huey majors.
- Keep each install in a fresh virtualenv outside the checkout, use normal PyPI
  dependencies with inherited pip settings disabled, and run pip check before
  application smoke checks. All failures must fail the workflow.
- Preserve prerelease guards and publication permissions. No production upload,
  workflow dispatch, tag/version change, commit, or push is authorized here.
- Add focused tests and docs. Validate with the existing TestPyPI beta and mock
  production-index responses; production live validation awaits a future release.

Implementation and verification:

- Added explicit --index pypi to the existing verified-wheel downloader, retaining
  its historical filename, default TestPyPI behavior, no-dependencies download,
  exact version, bounded visibility retries, and SHA-256 failure handling.
- Production verification now downloads the wheel after attestation checks and
  runs the existing native/named smoke checks on Huey 2.6 / Django 5.2 and Huey 3 /
  Django 6.1, passing the release tag through a quoted environment variable.
- Clean-wheel installs disable inherited pip configuration/environment settings,
  explicitly select normal PyPI without cache, and run pip check before app checks.
  Existing prerelease guards, OIDC permissions, package version, and app behavior
  are unchanged.
- Focused release-tool tests: 12 passed, covering both index selections, altered
  downloads, retry exhaustion, CLI index forwarding, isolated installs, and
  propagation of installation/dependency/smoke failures. Full baseline suite:
  145 passed, 23 skipped (Huey 3-only and opt-in service cases).
- Downloaded the existing original TestPyPI beta-2 wheel and matched its checked
  SHA-256. All four real native/named clean installs, pip consistency checks, and
  app smoke checks passed with both Huey majors. The production-index download
  path is covered by mocked responses; live production verification awaits an
  authorized future production release.
- Ruff lint/format including .github/scripts, actionlint, strict MkDocs,
  disposable-copy pre-commit, Hatch, Twine strict checks, and diff checks passed.
- Updated source archive includes the helpers, workflow, and tests; an extracted
  archive rebuilt an identical wheel. The application wheel is byte-identical
  to published beta 2; runtime dependencies and licenses are unchanged.
- No package publication, workflow dispatch, remote modification, version/tag
  change, staging, commit, or push occurred. Changes remain on the uncommitted
  codex/production-installation-tests branch.

### 2026-12-13 - Commit and merge the installation-test automation

Prompt:

> commit the changes, push and open a PR, then merge it once CI passes

Authorized scope:

- Commit the reviewed installation-test workflow, helper/test changes, docs, and
  feature records on codex/production-installation-tests; push to origin and open
  a PR to main. Merge only after all checks pass for the current PR head.
- Preserve repository protections, the prerelease guards, and published beta-2
  artifacts. Package publication, workflow dispatch, and tag changes remain excluded.
- The preceding validation remains applicable: 145 tests passed, four live clean
  installs passed, and lint/hooks/docs/Hatch/Twine/source-rebuild checks passed.
