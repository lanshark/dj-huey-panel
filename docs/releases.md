# Releases

## 0.1.0 beta

The current candidate is **0.1.0 beta 2**, encoded as package version
`0.1.0b2` and GitHub tag `v0.1.0b2`. It is intended for TestPyPI and a GitHub
prerelease only. **This beta must not upload to production PyPI.** The previous
`0.1.0b1` rehearsal is retained in the historical record below.

After the GitHub prerelease is published, install its attached wheel while
resolving dependencies from normal PyPI:

```sh
python -m pip install \
  'dj-huey-panel[django-huey,redis] @ https://github.com/lanshark/dj-huey-panel/releases/download/v0.1.0b2/dj_huey_panel-0.1.0b2-py3-none-any.whl'
```

For native `huey.contrib.djhuey`, omit the `django-huey` extra. To test the
TestPyPI artifact instead, download only this package from that index, then
install the downloaded wheel with dependencies from normal PyPI:

```sh
python -m pip download --no-deps --only-binary=:all: \
  --index-url https://test.pypi.org/simple/ 'dj-huey-panel==0.1.0b2'
python -m pip install './dj_huey_panel-0.1.0b2-py3-none-any.whl[django-huey,redis]'
```

The GitHub release must be marked as a prerelease. The release workflow runs
checks and tag/version validation but skips production publishing and its
verification job. Later betas increment the beta number; production publication
requires separate authorization. During beta testing, review release notes
before upgrading because behavior may change in response to feedback.

## Draft beta release notes

Beta 2 adds the aligned reference container, explicit publish attestations and
verification for both distributions, strict Twine checks, and the prerelease
production-publishing guard. Runtime support and application behavior are unchanged.

- Django Admin queue inspection for native `huey.contrib.djhuey` and named
  `django-huey` queues, preserving queued tasks and application results.
- Optional database history, individual execution attempts, filtering, cleanup,
  and visible recording failures.
- Staff access, optional extra permissions, and payload redaction.
- Huey 2.6 and 3 support, including timeout and rate-limit history.
- Hatch-built wheel/source distributions, packaged templates/static assets,
  retained MIT attribution, and an executable example application.

The baseline and reference container use Python 3.12 / Django 5.2 LTS / Huey 2.6.
Additional supported CI pairs and both Huey majors are listed in
[Compatibility](compatibility.md).
History uses Django's `default` database and the panel uses the default Admin
site. Consumer heartbeat, task cancellation, manual retry, and queue purge are
outside the beta scope. See [Features and limits](features.md).

## Repository and documentation

The maintainer owns [lanshark/dj-huey-panel](https://github.com/lanshark/dj-huey-panel).
It is public following the maintainer's explicit visibility-change request.
GitHub ownership does not establish PyPI project ownership; confirm access to the package name
before configuring its publisher.

The documentation address is
[lanshark.github.io/dj-huey-panel](https://lanshark.github.io/dj-huey-panel/).
The workflow in `.github/workflows/docs.yml` builds MkDocs strictly, uploads a
Pages artifact, and deploys through `github-pages` on documentation/configuration
pushes to `main`. It also supports manual dispatch from `main`. Documentation
tracks `main` and can describe unreleased changes. It deploys independently of
PyPI; no `gh-pages` branch is needed.

As verified on 2026-12-02, Pages is enabled with the **GitHub Actions** source
and HTTPS enforcement. The `github-pages` environment allows only the `main`
branch, with automatic deployment and no required reviewer. Beta preparation was
pushed as `6de6b19`, and its first
[Pages deployment](https://github.com/lanshark/dj-huey-panel/actions/runs/47020942972)
completed successfully.

To inspect or restore the publishing source, use **Settings → Pages → Build and
deployment → Source → GitHub Actions**. Both the repository and deployed
documentation are public. Hosting and protection capabilities depend on the
GitHub plan. See
[GitHub Pages availability](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Deployment environments

`github-pages` and `testpypi` are configured with branch `main` as their sole
deployment rule and no required reviewer. The TestPyPI Trusted Publisher was
verified through the successful rehearsal below. On 2026-12-13, production
`pypi` was verified with a tag-only `v*` deployment rule and required reviewer
`lanshark`, with self-review allowed. No environment approval or production upload
is authorized for this beta.

| Environment | Purpose | Allowed deployments | Approval |
| --- | --- | --- | --- |
| `github-pages` | Public documentation | Branch `main` only | Automatic after a strict build |
| `pypi` | Authorized non-prerelease publication | Tags matching `v*` only | Required reviewer `lanshark`; self-review allowed |
| `testpypi` | Publishing rehearsal | Branch `main` only | Manual rehearsal workflow |

Use **Selected branches and tags** for these restrictions: a branch rule `main`
for Pages/TestPyPI and a tag rule `v*` for production PyPI. The required maintainer
reviewer and self-review allowance are configured for `pypi`; additional
independent reviewers can be added later.
Environment and reviewer support varies by plan and repository visibility; see
[GitHub environment availability](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).

Use OIDC Trusted Publishing for PyPI and TestPyPI with separate publisher records.
No long-lived publishing token is needed. The production publisher identifies
owner `lanshark`, repository `dj-huey-panel`, workflow `python-publish.yml`, and
environment `pypi`. A new PyPI project can use a
[pending publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/).

The authenticated PyPI account's pending publisher was verified on 2026-12-13:
project `dj-huey-panel`, repository `lanshark/dj-huey-panel`, workflow
`python-publish.yml`, environment `pypi`. It remains pending and does not reserve
the package name; production uploading has not been tested.

The production package workflow publishes only non-prerelease GitHub releases
after their checks pass and the `pypi` environment is approved. Published GitHub
prereleases run checks but skip production publishing and verification. TestPyPI
runs only by manual dispatch. See [ADR 0009](adr/0009-keep-prereleases-off-production-pypi.md).

## Publish attestations

Both publishing workflows explicitly enable `attestations: true` in the PyPA
publishing action. This is already the action's default under Trusted Publishing;
it uses GitHub's OIDC identity and Sigstore, without a signing key maintained by
this project. See [PyPI's attestation guide](https://docs.pypi.org/attestations/producing-attestations/).

After publication, a separate read-only job checks the wheel and source archive
with `tools/check_attestations.py`. It compares the downloaded bytes and index
SHA-256 with the exact checked files, verifies signatures and transparency proofs
using `pypi-attestations`, and requires a PyPI publish attestation from the expected
GitHub repository and workflow. The index's publisher environment must also match;
this environment field is metadata from PyPI, not a separate signed certificate claim.
Transient index/network errors are retried for a bounded period; invalid files,
signatures, or publisher identities fail verification. A failure occurs after
publication and cannot undo an upload.

For a future authorized production upload, the same verification job then uses
`tools/check_testpypi.py --index pypi` to download only the exact published wheel
without dependencies or cache, comparing its SHA-256 with the checked artifact.
The helper retains its historical filename and TestPyPI default. It runs
`tools/check_wheel.py` twice against the verified download: Huey 2.6 / Django 5.2
and Huey 3 / Django 6.1, each with separate native and named virtual environments
outside the checkout. Installs use normal PyPI with inherited pip configuration
disabled, run `pip check`, then exercise migrations, permissions, redaction,
history, templates, and static files. Failures fail the verification job.
Prereleases skip this entire production job; this does not publish the current
beta to production.

| Index | Expected repository | Workflow | Environment |
| --- | --- | --- | --- |
| TestPyPI | `lanshark/dj-huey-panel` | `testpypi.yml` | `testpypi` |
| PyPI | `lanshark/dj-huey-panel` | `python-publish.yml` | `pypi` |

The existing TestPyPI `0.1.0b1` files already expose publish attestations for the
[wheel](https://test.pypi.org/integrity/dj-huey-panel/0.1.0b1/dj_huey_panel-0.1.0b1-py3-none-any.whl/provenance)
and [source archive](https://test.pypi.org/integrity/dj-huey-panel/0.1.0b1/dj_huey_panel-0.1.0b1.tar.gz/provenance).
Both files passed downloaded-byte and cryptographic attestation verification on
2026-12-13; changed signatures/digests and forged repository/workflow metadata
were rejected.
Production verification will first run when a production package is published.
These attestations establish publishing identity and artifact integrity;
SLSA build provenance is a separate enhancement. See
[ADR 0008](adr/0008-verify-publish-attestations.md).

## TestPyPI rehearsal

For beta 2, run this workflow from the intended `main` revision and require all
checks, Twine validation, publication, both-distribution attestations, and clean
native/named installation checks to pass. Tag that exact revision and attach its
`release-dists` wheel/source archive to the GitHub prerelease. Do not rebuild
files for the GitHub release. The production job must be skipped for that event.


The first rehearsal completed successfully on **2026-12-02** for `0.1.0b1` at
commit `850f40d`. [Run 47023832557](https://github.com/lanshark/dj-huey-panel/actions/runs/47023832557)
passed all 14 jobs: nine runtime combinations, two Redis/PostgreSQL jobs,
distribution checks, OIDC publication, and post-publication verification. The
downloaded wheel's SHA-256 matched the checked artifact, and native/named
installations passed with Huey 2.6 and 3. The beta is available on
[TestPyPI](https://test.pypi.org/project/dj-huey-panel/0.1.0b1/).

The GitHub environment, workflow, and TestPyPI publisher are configured. For
maintenance, inspect the project's publisher in
[TestPyPI publishing settings](https://test.pypi.org/manage/account/publishing/).
When setting up a new project, use a pending publisher; existing projects use
their project-level publisher settings. The current publisher fields are:

| Field | Value |
| --- | --- |
| PyPI project name | `dj-huey-panel` |
| GitHub owner | `lanshark` |
| Repository | `dj-huey-panel` |
| Workflow filename | `testpypi.yml` |
| Environment | `testpypi` |

TestPyPI has separate accounts and publisher records from real PyPI. Do not add
this rehearsal publisher to real PyPI. To rehearse a new candidate version, run
**Actions → TestPyPI rehearsal → Run workflow → main**, or:

```sh
gh workflow run testpypi.yml --repo lanshark/dj-huey-panel --ref main
```

The manual dispatch captures the `main` commit SHA. The workflow runs the shared
checks for that immutable revision, publishes their exact distributions to
TestPyPI, and downloads the same wheel version without dependencies. A SHA-256
comparison must match the checked artifact before clean native/named smoke
installations run on both Huey majors, resolving dependencies from normal PyPI.
Index visibility lag is retried for a bounded period.
The verification job also checks both distributions and their publish attestations
as described above.

Rehearsals create no GitHub release or production PyPI upload. TestPyPI versions
cannot be replaced with different files: increment the beta number before
rehearsing changed package contents under a new version. See
[ADR 0007](adr/0007-rehearse-main-commits-on-testpypi.md).

## Beta publication checklist

1. Confirm version `0.1.0b2`, tag `v0.1.0b2`, prerelease-only scope, and the
   verified GitHub/PyPI publisher configuration. Do not approve a production upload.
2. Build both distributions and require `python -m twine check --strict dist/*`,
   clean-wheel checks, strict docs, and full CI on the intended revision.
3. Run the manual TestPyPI rehearsal from `main`; require publication, byte/hash,
   attestation, and native/named installation checks to pass.
4. Download that run's `release-dists` artifact. Create tag `v0.1.0b2` at its exact
   commit and publish GitHub prerelease **0.1.0 beta 2** with those exact files.
5. Verify the release flag, attached artifact hashes, release checks, skipped
   production publishing/verification jobs, and the separate Pages deployment.
   Record feedback and defer other recommendations until these steps pass.

See the [contributor release procedure](development.md#release-setup-and-procedure),
[ADR 0006](adr/0006-publish-betas-and-deploy-pages-independently.md), and
[ADR 0009](adr/0009-keep-prereleases-off-production-pypi.md).
