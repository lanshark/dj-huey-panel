# Feature History: Contributor Workflow

## 2026-12-02 - Adapt the added contributor and maintenance files

Prompt:

> I have added CONTRIBUTING.md, SECURITY.md, .github/ISSUE_TEMPLATE,
> .github/dependabot.yml, .editorconfig .pre-commit-config.yaml
> .github/pull_request_template.md yamllint.yml and related files. Edit them to
> reflect this repository, but do not yet commit them

Follow-up:

> I added the missing script

> enable discussions

Intent before implementation:

- Adapt the supplied django-copier documents/configuration to this reusable
  Django/Huey app and include the provided action-pin updater in the review.
- Retain the supplied security reporting contact, align Python/YAML style and
  validation commands, and separate dependency automation responsibilities.
- Enable Discussions as requested. No staging, commits, pushes, secrets, labels,
  or PRs are authorized by this task.

Initial evidence:

- Working branch is `prep-release`, at 56f3eb2; added files are untracked.
- Supplied content targets a Copier template, four-space YAML, and unrelated
  generated application/deployment features. The package uses Hatch and PEP 621.
- Preserved copies of the supplied files in a temporary backup before editing.
- Repository labels include bug, documentation, enhancement, question,
  dependencies, and python. Discussions was disabled; the authorized API change
  returned `has_discussions: true` for lanshark/dj-huey-panel.

Implementation summary:

- Rewrote contributor/security guidance and GitHub issue/PR templates for the
  Django/Huey package, its beta support and integrations, actual validation
  commands, existing labels, and the supplied private reporting email.
- Enabled GitHub Discussions through the authorized repository setting and linked
  the correct repository, Pages docs, Discussions, and security policy.
- Aligned EditorConfig/pre-commit/yamllint with Python line length 120 and
  two-space YAML. Preserved generated Copier assets and literal HTML/CSS/ignore
  file text instead of rewriting unrelated files during whitespace checks.
- Pointed Dependabot at root PEP 621 metadata and the example Dockerfile. Retained
  the provided nightly updater for hooks and numeric Action tags; removed copied
  template paths, historical PR commentary, and competing Action-update ownership.
- Adapted the supplied script for this repo, quoted/subpath Action references,
  stable full-version selection, no downgrades, and preservation of SHA/channel/
  local/Docker references. Added five focused offline regression cases.
- Included maintenance scripts in Ruff/CI guidance and added root community/tooling
  files to the source archive. No runtime requirements or application assets changed.
- Confirmed AUTOUPDATE_PAT is absent; the new workflow skips with a clear summary
  until the maintainer configures its documented repository-scoped permissions.

Verification:

- Five updater regression cases passed. Full Ruff lint/format and actionlint passed.
- Pre-commit config validated; all applicable hooks passed against every indexed
  file in a disposable copy, including the new untracked files. No real-checkout
  staging or hook installation was performed.
- Yamllint passed for all repository YAML (with the managed Copier answers
  excluded). Issue forms passed structural/ID/type/label checks, and contributor/
  security local documentation links resolve.
- Strict MkDocs and `git diff --check` passed. Original template-project references
  were removed from current contributor/community files.
- Hatch built both distributions. The source includes the new documents, configs,
  script, templates, and tests; the wheel is byte-identical to the previously
  verified TestPyPI beta (SHA-256 7852ecb7eada39c7444cc2eed40c1946110a9e15d78bb03080a5e96d76425c63).
- No live updater run, secret/label/PR changes, staging, commit, push, or package
  publication. The branch remains prep-release and HEAD remains 56f3eb2.

## 2026-12-03 - Commit and merge contributor preparation

Prompt:

> commit the changes, push and create a PR, then merge it

Intent:

- Commit the reviewed contributor/community/tooling changes on `prep-release`,
  push the branch, and open a PR against `main`.
- Validate the proposed revision and wait for PR checks/review status before
  merging without bypassing repository protections.
- Preserve repository settings and secrets; package publication and branch
  deletion are outside this request.

### 2026-12-12 - Keep example updates within the supported Python baseline

Prompt:

> Fix the Python version mismatch and align the example, CI, and support documentation before we release the beta. Make the repository public

Intent before implementation:

- Restrict the example Docker dependency to Python 3.12 patch updates and
  refresh contributor guidance now that the repository is public.
- Preserve the newer merged hook/Action pins and existing maintenance workflow.
- The compatibility feature records the baseline/container CI changes.

Implementation and verification:

- Dependabot ignores Python image semver-major and semver-minor updates, keeping
  the reference container on Python 3.12 while permitting compatible patch updates.
- Contributor guidance now describes public forks, the baseline, and deliberate
  interpreter-series changes. Existing hook/Action pins and updater are preserved.
- All pinned pre-commit hooks passed in a disposable Git copy, including Ruff,
  YAML/TOML syntax, strict yamllint, whitespace, symlinks, and private-key checks.
- Actionlint, strict MkDocs, Ruff lint/format including .github/scripts, and
  git diff checks passed. Nothing was staged, committed, or pushed.
