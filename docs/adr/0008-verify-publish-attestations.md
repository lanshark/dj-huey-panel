# ADR 0008: Verify Publish Attestations

## Status

Accepted

## Date

2026-12-13

## Context

Issue 5 requested signed provenance through GitHub Actions. Both publishing
workflows already use the PyPA action with Trusted Publishing, which emits PyPI
publish attestations by default. The existing TestPyPI beta has attestations for
both distributions, but our post-publication check only compares wheel bytes.

## Decision

- Set `attestations: true` explicitly for TestPyPI and production PyPI.
- Verify every checked wheel and source archive after publication in separate
  read-only jobs. Preserve the existing installed-wheel checks.
- Use the public `pypi-attestations` API to verify signatures, transparency proofs,
  the expected GitHub repository/workflow, artifact digest, and publish predicate.
  Also require the index's publisher environment metadata to match configuration.
- Compare the published file bytes with the checked artifact. Retry only
  transient index/network errors; invalid provenance fails verification.
- Keep verification dependencies in the development extra. Retain job-scoped
  OIDC permissions and publish the exact checked files.

## Consequences

- A verification failure is visible after publication; it cannot undo an upload.
- These attestations establish publishing identity and artifact integrity. They
  do not claim how the artifact was built or provide SLSA build provenance.
- Local verification needs network access to the index and Sigstore trust data.
- Production publisher setup and package publication remain separate actions.

## Alternatives Considered

- Rely only on the default: attestations already exist, but release automation
  would not detect missing provenance or an unexpected publisher.
- Check JSON metadata alone: does not verify signatures or transparency proofs.
- Add a separate GitHub build-attestation workflow: a distinct feature beyond
  the publish-attestation requirement in this issue.

## References

- [Issue 5](https://github.com/lanshark/dj-huey-panel/issues/5)
- [PyPI attestations](https://docs.pypi.org/attestations/producing-attestations/)
- [Integrity API](https://docs.pypi.org/api/integrity/)
