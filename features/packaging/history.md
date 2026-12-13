# Feature History: Hatch Packaging

This append-only record preserves prompts, implementation summaries, and verification
results. Current normative behavior remains in `feature.md`.

## Prompt and Implementation History

### 2026-12-02 - Adopt Hatch and remove legacy packaging files

Prompt:

> I want to convert to use hatch for the build system, and eliminate setup.py and
> requirements.txt

The initial checkout was detached at an older conversion commit. The maintainer
cleaned up the checkouts; implementation proceeds from clean `main` at cb1354b,
which includes the approved workflow and Huey 3 support.

Intent:

- Adopt Hatchling/Hatch, consolidate distribution selection in pyproject.toml,
  remove the redundant build files, and validate installed artifacts and source
  archive rebuilding without changing application behavior.

Affected documents:

- `features/packaging/feature.md`
- `features/packaging/SKILL.md`
- `docs/adr/0005-use-hatch-for-packaging.md`
- pyproject.toml, build commands, coverage configuration, and contributor docs.

Implementation summary:

- Switched the backend to `hatchling>=1.27` and the development build frontend to
  Hatch. Kept metadata, dependency extras, entry points, and distribution file
  selection in pyproject.toml without changing runtime requirements.
- Replaced setuptools package discovery/data rules and MANIFEST.in with explicit
  Hatch wheel/source targets. Wheels contain the application and metadata;
  archives retain canonical workflow documents and development assets, including
  CI configuration and Docker Compose, while honoring ignore rules.
- Removed setup.py, requirements.txt, and MANIFEST.in. Updated Makefile/CI build
  commands, agent instructions, coverage configuration, contributor docs, and
  architecture/navigation references to ADR 0005.

Verification:

- `python -m hatch build /tmp/dj-huey-panel-hatch-dist`: built wheel and source
  archive using Hatch 1.18.2 / Hatchling 1.33.0.
- Inspected all 45 wheel entries and 129 source entries. Verified every application
  file, migrations, templates, static assets, entry point, dependency extras,
  Python requirement, MIT metadata, and both unmodified license notices. Verified
  source development assets and absence of legacy build files and local caches.
- Extracted the archive outside the checkout; `python -m build --wheel
  --no-isolation` with Hatchling produced a byte-identical wheel.
- Built both artifacts with the minimum Hatchling 1.27.0, including a wheel built
  from its source archive. Verified matching application assets and PEP 639 license
  metadata/notices.
- `tools/check_wheel.py --release-tag v0.1.0`: all four clean installations passed
  (native and named integrations on Django 5.2.20 / Huey 2.6.0 and Django 6.1.4 /
  Huey 3.5.4). Each checks migrations, permissions, redaction, history health,
  cleanup, templates, and static files; Huey 3 also checks its signal outcomes.
- Installed `-e '.[dev,redis]'` into a fresh temporary environment with Python
  3.12.14 / Django 5.2.20 / Huey 2.6.0. Confirmed imports resolve to the checkout
  and Hatch is available through the development extra.
- Baseline editable test suite: 111 passed, 23 skipped (15 Huey 3-only tests and
  eight opt-in service tests). Redis/PostgreSQL service tests and the full runtime
  matrix were not repeated for this packaging-only change.
- Ruff lint/format, Django system/migration checks, strict MkDocs build,
  actionlint, and `git diff --check` passed.
- No staging, commit, push, or publication performed.

## Consolidated Implementation Notes

- Hatchling is the build backend; Hatch is a development dependency, not a runtime
  requirement. Both ordinary and editable installation use pyproject.toml.
- Canonical agent documents ship in source archives; skill symlinks and Copier
  updates require a Git checkout, as before this migration.

## Consolidated Verification Notes

- Use clean-wheel smoke checks for both integrations and both Huey majors when
  changing packaging. Rebuild from an extracted source archive outside the Git
  checkout to catch missing files and validate the declared minimum backend.

### 2026-12-02 - Package the first beta

Prompt:

> Update the release documentation - for now this is a 0.1.0 beta release -
> update the specs accordingly.

Intent:

- Set package version `0.1.0b1`, add the beta classifier and project links, and
  preserve the build/backend/runtime constraints. The full prompt and release
  decisions are recorded in `features/releases/history.md` and ADR 0006.

Implementation and verification:

- Set `0.1.0b1`, the Beta classifier, and five project URLs in pyproject.toml.
  Updated release-facing README content while preserving dependencies/assets.
- Built wheel/source archives and inspected beta/tag metadata, project URLs,
  runtime files, licenses, source assets, and wheel boundaries.
- Native/named clean-wheel checks passed on Huey 2.6 and 3 with tag `v0.1.0b1`;
  final tag `v0.1.0` was rejected. See the release feature history for Pages
  configuration and remaining publication work.

### 2026-12-02 - Include contributor assets in source archives

Prompt:

> Edit the added CONTRIBUTING.md, SECURITY.md, issue templates, dependency/editor/
> pre-commit/YAML configuration and related files to reflect this repository;
> do not yet commit them.

Intent:

- Include the new root contributor/security documents and local tooling configs
  in Hatch's explicit source selection. GitHub assets are already selected by
  the `.github` directory. Keep wheel contents and runtime metadata unchanged.
- The full request, script follow-up, and verification are recorded in the
  contributor-workflow feature history.

Verification:

- Hatch built wheel/source artifacts. Source inspection confirmed the contributor
  documents, local config, issue templates, helper, and regression tests are present.
- Wheel contents and metadata remain byte-identical to the TestPyPI-verified beta;
  only the source archive's development assets changed. No commit or push performed.

### 2026-12-12 - Include the example build-context rules in source archives

Prompt:

> Fix the Python version mismatch and align the example, CI, and support documentation before we release the beta. Make the repository public

Intent before implementation:

- Include the root .dockerignore with the example's source distribution so
  container builds use the same clean context from Git or source archives.
- Preserve package metadata, wheel boundaries, and the beta version.

Implementation and verification:

- Included .dockerignore in the source whitelist, keeping VCS state, local
  configuration, caches, build outputs, and runtime databases out of image builds.
- Hatch built both distributions. Source archive inspection confirmed Dockerfile,
  Compose, and context rules are present without Git/venv/database files.
- A wheel rebuilt from the extracted source archive outside the checkout is
  byte-identical to the original. Wheel boundaries and both license notices pass.
- tools/check_wheel.py passed native/named clean installs with Django 5.2 and
  Huey 2.6, including beta-tag metadata and application smoke checks.
- Wheel SHA-256 is unchanged from the successful TestPyPI rehearsal:
  7852ecb7eada39c7444cc2eed40c1946110a9e15d78bb03080a5e96d76425c63.
- Package/runtime metadata and version remain unchanged; no commit or push.

Container follow-up:

- The maintainer pointed out that Podman is available. An actual image probe
  caught the initial context patterns missing nested SQLite data; exclusions now
  use recursive **/ patterns. A rebuilt image passed the clean-context probe.
- Rebuilt distributions after this fix and confirmed the source archive contains
  the exact current .dockerignore. Wheel SHA-256 remains identical to TestPyPI.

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

- Added pypi-attestations>=0.0.32,<0.1 only to the dev extra; wheel metadata
  inspection confirms ordinary application installs do not require it.
- The source archive includes the verifier, regression tests, and ADR. Wheels
  remain limited to dj_huey_panel and distribution metadata, with license notices.
- Hatch builds and an isolated source-to-wheel rebuild passed; the rebuilt wheel
  is byte-identical to this change's original wheel. Clean native/named installed
  wheel checks passed on Django 5.2 / Huey 2.6.
- Development metadata changes mean these new distributions differ from the old
  TestPyPI beta. Live attestation validation deliberately used downloaded original
  0.1.0b1 files, and no replacement upload or version change was attempted.
- Full pytest (136 passed, 23 skipped), lint/format, hooks in a disposable copy,
  actionlint, strict docs, and diff checks passed. No commit or push performed.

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
