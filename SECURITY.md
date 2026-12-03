# Security Policy

## Supported versions

During the 0.1.0 beta series, fixes are developed on `main` and included in the
next beta or release. Use the latest available beta; earlier beta versions do
not have separate maintained branches. Production PyPI publication is still
pending; TestPyPI rehearsal availability is recorded in [release notes](docs/releases.md).

The [compatibility policy](docs/compatibility.md) defines supported Python,
Django, Huey, and integration combinations. Keep application dependencies on
supported, patched versions as well.

## Reporting a vulnerability

Report vulnerabilities privately to [ssharkey@lanshark.com](mailto:ssharkey@lanshark.com)
with the subject `dj-huey-panel security report`. Use this channel instead of
public issues or Discussions for security-sensitive details.

Include, where possible:

- The affected package version or commit, Python/Django/Huey versions, and
  integration (`huey.contrib.djhuey` or `django_huey`).
- A description of the impact and a minimal reproduction using synthetic tasks.
- Relevant panel settings, permission configuration, and whether history is enabled.
- Any suggested mitigation or proposed fix.

Remove credentials, customer data, production task payloads, and broker connection
secrets from examples. Maintainers will investigate reports and coordinate a fix
and disclosure with the reporter.

## Scope

Reports about panel authentication/authorization, cross-queue task/history access,
payload persistence/display redaction, unintended queue/result modification, or
unsafe package/automation behavior are in scope.

History is optional, best effort telemetry. Missing events and the absence of a
consumer heartbeat are documented limitations. The example application uses
SQLite/development settings and a fixed example secret; use your application's
production configuration for deployment.

Report vulnerabilities in Django, Huey, other dependencies, or an application's
own task code to their respective maintainers. Describe any panel-specific impact
in your report when relevant.

## Disclosure

After a fix is available, maintainers will document impact, affected versions,
and remediation in release notes. Reporters may be credited with their permission.
