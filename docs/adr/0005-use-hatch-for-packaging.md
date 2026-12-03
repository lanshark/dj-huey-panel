# ADR 0005: Use Hatch for Packaging

## Status

Accepted

## Date

2026-12-02

## Context

The project declared modern metadata in pyproject.toml but still used
setuptools, a setup.py shim, requirements.txt, and MANIFEST.in. The maintainer
requested Hatch and removal of the two legacy entry files.

## Decision

- Use Hatchling (`hatchling.build`, version 1.27+) as the PEP 517/660 backend.
- Use Hatch as the normal build frontend, installed through the dev extra.
- Keep metadata, dependency extras, and explicit wheel/source file selection in
  pyproject.toml; remove setup.py, requirements.txt, and MANIFEST.in.
- Keep the wheel limited to the application plus distribution metadata. Include
  development documentation, tests, examples, tools, workflow files, and license
  notices in the source archive while excluding local caches and databases.
- Preserve the current runtime support and optional integrations.

## Consequences

- Contributors and CI build with `python -m hatch build`.
- Installation uses the package/extras declared in pyproject.toml.
- Source archives must rebuild independently through standard PEP 517 tooling.
- Clean wheel and editable-install checks guard package data and import behavior.
- The supported minimum backend must preserve PEP 639 license metadata.

## Alternatives Considered

- Keep setuptools with a pyproject-only configuration: would remove the shim but
  would not satisfy the requested backend migration.
- Keep MANIFEST.in alongside Hatch: Hatchling does not use setuptools manifests;
  retaining one would create a misleading second source of file-selection rules.

## References

- [Hatch build configuration](https://hatch.pypa.io/latest/config/build/)
- [Hatch builds](https://hatch.pypa.io/latest/build/)
