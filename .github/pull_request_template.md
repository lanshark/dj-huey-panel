## Problem and resulting behavior

<!-- Describe the concrete problem, what changes, and why. Link related issues. -->

## Areas affected

- [ ] Queue resolution / native or named Huey integration
- [ ] Read-only task, schedule, or result inspection
- [ ] History, attempts, recording health, or cleanup
- [ ] Admin views, permissions, payload redaction, templates, or static files
- [ ] Example application
- [ ] Packaging, compatibility policy, dependencies, or CI
- [ ] Documentation / contributor tooling

## Validation

<!-- List commands/results and explain applicable checks you could not run. -->

- [ ] Relevant pytest cases pass, including regression coverage for behavior changes
- [ ] Ruff lint and format checks pass (Python line length 120)
- [ ] Pre-commit hooks pass
- [ ] Django system/migration checks pass when applicable
- [ ] Strict MkDocs build passes for documentation changes
- [ ] Wheel build/clean installation checks pass for packaging changes
- [ ] Redis/PostgreSQL tests pass when changes require real-service validation

## Compatibility and behavior

<!-- State Python/Django/Huey versions and native/named integration paths tested. -->
<!-- Explain configuration changes, migrations, or beta upgrade guidance. -->

- [ ] Existing queue instances and application results are preserved
- [ ] Permissions, queue scoping, redaction, and optional history remain correct
- [ ] Feature requirements/history and relevant documentation are updated
- [ ] Durable scope/architecture changes have an ADR when needed
- [ ] License and attribution are retained

## Screenshots or additional context

<!-- Include Admin screenshots for UI changes and sanitized logs when useful. -->
<!-- Report undisclosed vulnerabilities privately using SECURITY.md. -->
