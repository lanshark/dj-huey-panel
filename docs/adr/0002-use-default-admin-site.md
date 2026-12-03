# ADR 0002: Integrate with Django's Default Admin Site

## Status

Accepted

## Date

2026-12-01

## Context

The package registers its navigation entry with `django.contrib.admin.site` and
uses that site's context and URLs. This implementation predates the ADR. During
architecture review, the maintainer confirmed that custom AdminSite support is
not required.

## Decision

Support integration with Django's default `admin.site`. Custom AdminSite
integration is outside the required scope.

## Consequences

- Retain the existing Admin registration, page context, authentication, and URL
  setup.
- Do not add site injection, alternate registration, or custom-site configuration
  as part of the current work.
- Applications can still have other AdminSite instances; the panel's supported
  integration targets the default site.

## Alternatives Considered

- Make the panel configurable for arbitrary AdminSite instances: not required by
  the maintainer and would expand registration, URL, context, and test contracts.
