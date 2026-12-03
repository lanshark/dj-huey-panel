# Releases

## 0.1.0 beta

The first planned release is **0.1.0 beta 1**, encoded as Python package version
`0.1.0b1` and GitHub tag `v0.1.0b1`. It has not been published. Mark the GitHub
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

The baseline is Python 3.12 / Django 5.2 LTS / Huey 2.6. Additional supported
CI pairs and both Huey majors are listed in [Compatibility](compatibility.md).
History uses Django's `default` database and the panel uses the default Admin
site. Consumer heartbeat, task cancellation, manual retry, and queue purge are
outside the beta scope. See [Features and limits](features.md).

## Repository and documentation

The maintainer owns [lanshark/dj-huey-panel](https://github.com/lanshark/dj-huey-panel).
It is currently private and will eventually become public. GitHub ownership
does not establish PyPI project ownership; confirm access to the package name
before configuring its publisher.

The intended documentation address is
[lanshark.github.io/dj-huey-panel](https://lanshark.github.io/dj-huey-panel/).
The workflow in `.github/workflows/docs.yml` builds MkDocs strictly, uploads a
Pages artifact, and deploys through `github-pages` on documentation/configuration
pushes to `main`. It also supports manual dispatch from `main`. Documentation
tracks `main` and can describe unreleased changes. It deploys independently of
PyPI; no `gh-pages` branch is needed.

As verified on 2026-12-02, Pages is enabled with the **GitHub Actions** source
and HTTPS enforcement. The `github-pages` environment allows only the `main`
branch, with automatic deployment and no required reviewer. The new workflow
must still be committed and pushed to `main`; the site becomes available after
its first successful deployment.

To inspect or restore the publishing source, use **Settings → Pages → Build and
deployment → Source → GitHub Actions**. Pages documentation will be public once
deployed. The current account permits Pages hosting from this private repository;
hosting and protection capabilities depend on the GitHub plan. See
[GitHub Pages availability](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Recommended deployment environments

The Pages environment is configured as described above. `pypi` and `testpypi`
have not been created; their settings below are recommendations. PyPI ownership
and Trusted Publisher configuration have not been verified.

| Environment | Purpose | Allowed deployments | Approval |
| --- | --- | --- | --- |
| `github-pages` | Public documentation | Branch `main` only | Automatic after a strict build |
| `pypi` | Real beta and final package publication | Tags matching `v*` only | Maintainer approval when the plan supports reviewers |
| `testpypi` (optional) | Publishing rehearsal | Selected candidate tags matching `v*` | Manual rehearsal workflow |

Use **Selected branches and tags** for these restrictions: a branch rule `main`
for Pages and a tag rule `v*` for publishers. Configure `pypi` with the maintainer
as a required reviewer once supported; allow self-review while there is only one
release maintainer. Additional independent reviewers can be added later. Private
repository environment and reviewer support varies by plan; see
[GitHub environment availability](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).

Use OIDC Trusted Publishing for PyPI and TestPyPI with separate publisher records.
No long-lived publishing token is needed. The production publisher identifies
owner `lanshark`, repository `dj-huey-panel`, workflow `python-publish.yml`, and
environment `pypi`. A new PyPI project can use a
[pending publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/).

The current package workflow publishes to real PyPI on every published GitHub
release, including beta prereleases, after its checks pass. A GitHub prerelease
is not a TestPyPI rehearsal. No TestPyPI workflow is configured yet. This reusable
Django package needs no hosted application `staging` or `production` environment;
representative application testing is separate from package publication.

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
5. Verify a clean PyPI installation for both integration paths and confirm the
   Pages workflow/site separately. Record beta feedback before the next release.

See the [contributor release procedure](development.md#release-setup-and-procedure)
and [ADR 0006](adr/0006-publish-betas-and-deploy-pages-independently.md).
