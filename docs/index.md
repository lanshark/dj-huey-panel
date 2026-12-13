# Django Huey Panel

**0.1.0 beta 2** (`0.1.0b2`) targets TestPyPI and a GitHub prerelease only. See the [release plan and beta notes](releases.md).

A Django Admin panel for named queues from `django-huey` or the single queue
provided by `huey.contrib.djhuey`. Inspect pending and scheduled tasks without
consuming them. Optional database history records task states and execution
attempts. Django Control Room discovery is optional; the panel works without it
and does not require Django Debug Toolbar.

## Start here

- [Installation](installation.md): requirements, both integrations, URL setup,
  and optional history.
- [Configuration](configuration.md): every panel setting, permissions, redaction,
  styling, cleanup, and custom backends.
- [Features and limits](features.md): navigation, task lookup, history states,
  and the limits of live inspection.
- [Compatibility](compatibility.md): supported runtimes, deployment coverage,
  and Huey 3 audit findings.
- [Troubleshooting](troubleshooting.md): setup errors, missing tasks, recording
  failures, and storage issues.
- [Development](development.md): run the example, tests, documentation, and
  distribution checks.
- [Architecture](architecture.md) and [vision](vision.md): draft summaries of
  current behavior and open project questions.
- [AI workflow](ai/workflow.md): document-first feature and ADR conventions for
  contributors using coding agents.

The panel reads queues and application results. Its management commands delete
only panel history or acknowledge a recording-failure marker. Live consumer
health and task-management actions are not implemented.

## License and attribution

Derived from work by Yasser Toruno and adapted for Huey by Scott Sharkey,
LANshark Consulting Group, LLC. Distributed under the MIT License, with both
copyright notices retained.

The agent workflow and scaffolding are adapted from
[agent-copier-template](https://github.com/lanshark/agent-copier-template), also
under the MIT License. Its notice is retained in the repository's
`THIRD_PARTY_NOTICES.md`.
