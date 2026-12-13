# Feature: Hatch Packaging

## Purpose

Build the Django package with Hatch/Hatchling using pyproject.toml as the single
source for metadata, dependency extras, and distribution file selection.

## Status

Accepted

## Requirements

- Use `hatchling.build` with a backend supporting PEP 639 license metadata.
- Use Hatch for normal contributor, Makefile, and CI build commands.
- Remove setup.py, requirements.txt, and the obsolete setuptools manifest.
- Preserve runtime requirements, optional extras, entry points, license notices,
  migrations, templates, static files, and the Python line length of 120.
- Keep wheels restricted to `dj_huey_panel` plus distribution metadata. Source
  archives include the example, tests, tools, documentation, and workflow assets.
- Include the example's root `.dockerignore` in source archives so container
  builds use the same context exclusions outside a Git checkout.
- Keep attestation verification tooling in the development extra and source
  archive; it must not become an application runtime dependency.
- Encode the current beta as `0.1.0b2`, with a Beta development-status classifier
  and project URLs; follow the release policy in `features/releases/feature.md`.
- Include Twine in development tools and run `twine check --strict` against both
  distributions in shared CI before uploading artifacts for publishing.

## Acceptance Criteria

- Hatch builds both distributions and a wheel can be rebuilt from the source
  archive outside the Git checkout.
- Native/named clean-wheel smoke checks pass on Huey 2.6 and 3 with normal pip
  dependency resolution. Editable installation works with Hatchling.
- Clean-wheel installs disable inherited pip configuration and caches, select
  normal PyPI explicitly, and pass pip check before application smoke checks.
- The declared minimum backend handles the selected build configuration and
  preserves license files and package data.
- Docs, code coverage configuration, and build commands reflect the new backend;
  legacy build files are absent from distributions.

## Constraints

- Do not change application/task behavior or the supported runtime matrix.
- Preserve the original package and template attribution. Do not commit or push
  as part of this build-system migration.

## Open Questions

- None for the requested migration.
