# Releases

## 0.1.0 beta

The first planned release is **0.1.0 beta 1**, encoded as Python package version
`0.1.0b1` and GitHub tag `v0.1.0b1`. The beta has passed its TestPyPI rehearsal;
production PyPI publication and a GitHub release are still pending. Mark the GitHub
release as a prerelease. Further betas use `0.1.0b2`, `0.1.0b3`, and so on;
the final release uses `0.1.0` after beta feedback has been addressed.

Once published to PyPI, install this beta explicitly:

```sh
# Native huey.contrib.djhuey integration:
python -m pip install 'dj-huey-panel==0.1.0b1'
# Named django-huey queues, with optional Redis support:
python -m pip install 'dj-huey-panel[django-huey,redis]==0.1.0b1'
```

The GitHub prerelease flag describes the GitHub release. Python installers use
the beta suffix in the package version; see
[Python versioning](https://packaging.python.org/en/latest/discussions/versioning/).
During beta testing, review release notes before upgrading; APIs and behavior
may change in response to feedback.

## Draft beta release notes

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
verified through the successful rehearsal below. Production `pypi` has not been created;
its settings below are recommendations, and PyPI ownership/publishing remains
unverified.

| Environment | Purpose | Allowed deployments | Approval |
| --- | --- | --- | --- |
| `github-pages` | Public documentation | Branch `main` only | Automatic after a strict build |
| `pypi` | Real beta and final package publication | Tags matching `v*` only | Maintainer approval when the plan supports reviewers |
| `testpypi` | Publishing rehearsal | Branch `main` only | Manual rehearsal workflow |

Use **Selected branches and tags** for these restrictions: a branch rule `main`
for Pages/TestPyPI and a tag rule `v*` for production PyPI. Configure `pypi` with
the maintainer as a required reviewer once supported; allow self-review while there is only one
release maintainer. Additional independent reviewers can be added later.
Environment and reviewer support varies by plan and repository visibility; see
[GitHub environment availability](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).

Use OIDC Trusted Publishing for PyPI and TestPyPI with separate publisher records.
No long-lived publishing token is needed. The production publisher identifies
owner `lanshark`, repository `dj-huey-panel`, workflow `python-publish.yml`, and
environment `pypi`. A new PyPI project can use a
[pending publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/).

The production package workflow publishes to real PyPI on every published GitHub
release, including beta prereleases, after its checks pass. The separate TestPyPI
workflow runs only by manual dispatch. Representative application testing is
separate from package publication.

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

1. Confirm the PyPI name, Trusted Publisher, `pypi` environment, and tag restrictions.
2. Complete the desired beta scope and representative Django application checks.
   The example is useful for functional testing; deployment validation should use
   the intended production configuration.
3. Build and check `0.1.0b1` artifacts, then commit/push the intended release
   revision when authorized. Require the full CI workflow to pass for that revision.
4. Publish GitHub prerelease **0.1.0 beta 1** with tag **`v0.1.0b1`** pointing at
   that revision. The release workflow rechecks it and publishes the tested files
   to PyPI through `pypi`.
5. Require the post-publication byte/attestation checks for both distributions to
   pass, verify a clean PyPI installation for both integration paths, and confirm
   the Pages workflow/site separately. Record beta feedback before the next release.

See the [contributor release procedure](development.md#release-setup-and-procedure)
and [ADR 0006](adr/0006-publish-betas-and-deploy-pages-independently.md).
