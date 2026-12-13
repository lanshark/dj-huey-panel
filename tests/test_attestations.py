"""Release verification rejects unexpected identities, changed files, and unsigned releases."""

import hashlib
import json
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.error import HTTPError

import pytest
from pypi_attestations import Distribution, GitHubPublisher, VerificationError

from tools import check_attestations as checker


@pytest.fixture
def publisher():
    return GitHubPublisher(repository="lanshark/dj-huey-panel", workflow="testpypi.yml", environment="testpypi")


@pytest.fixture
def distribution():
    return Distribution(name="dj_huey_panel-0.1.0b1-py3-none-any.whl", digest="a" * 64)


def provenance(publisher, attestation):
    return SimpleNamespace(attestation_bundles=[SimpleNamespace(publisher=publisher, attestations=[attestation])])


def test_requires_crypto_verification_with_expected_identity_and_checked_digest(publisher, distribution):
    attestation = Mock()
    attestation.verify.return_value = (checker.PUBLISH_PREDICATE, None)
    checker.verify_provenance(provenance(publisher, attestation), distribution, publisher)
    attestation.verify.assert_called_once_with(identity=publisher, dist=distribution)


@pytest.mark.parametrize(
    "changed",
    [{"repository": "other/repository"}, {"workflow": "other.yml"}, {"environment": "pypi"}],
)
def test_rejects_unexpected_publisher(publisher, distribution, changed):
    unexpected = publisher.model_copy(update=changed)
    attestation = Mock()
    with pytest.raises(ValueError, match="No verified PyPI publish attestation"):
        checker.verify_provenance(provenance(unexpected, attestation), distribution, publisher)
    attestation.verify.assert_not_called()


def test_rejects_missing_attestations(publisher, distribution):
    with pytest.raises(ValueError, match="No verified PyPI publish attestation"):
        checker.verify_provenance(SimpleNamespace(attestation_bundles=[]), distribution, publisher)


def test_signature_failure_is_not_accepted_or_retried(publisher, distribution):
    attestation = Mock()
    attestation.verify.side_effect = VerificationError("invalid signature")
    with pytest.raises(VerificationError, match="invalid signature"):
        checker.verify_provenance(provenance(publisher, attestation), distribution, publisher)
    assert attestation.verify.call_count == 1


def test_slsa_provenance_does_not_satisfy_publish_requirement(publisher, distribution):
    attestation = Mock()
    attestation.verify.return_value = ("https://slsa.dev/provenance/v1", {})
    with pytest.raises(ValueError, match="No verified PyPI publish attestation"):
        checker.verify_provenance(provenance(publisher, attestation), distribution, publisher)


@pytest.mark.parametrize("tampered", ["metadata", "download"])
def test_rejects_changed_artifact_before_signature_verification(tmp_path, monkeypatch, publisher, tampered):
    path = tmp_path / "dj_huey_panel-0.1.0b1-py3-none-any.whl"
    path.write_bytes(b"checked artifact")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    metadata = {
        "urls": [
            {
                "filename": path.name,
                "digests": {"sha256": "0" * 64 if tampered == "metadata" else digest},
                "url": "https://test-files.pythonhosted.org/example.whl",
            }
        ]
    }
    responses = [json.dumps(metadata).encode(), b"changed artifact"]
    fetch = Mock(side_effect=responses)
    monkeypatch.setattr(checker, "read_url", fetch)
    with pytest.raises(ValueError, match="SHA-256 differs from checked artifact"):
        checker.verify_distribution(path, "testpypi", publisher)
    assert fetch.call_count == (1 if tampered == "metadata" else 2)


def test_complete_publication_checks_bytes_then_signed_provenance(tmp_path, monkeypatch, publisher):
    path = tmp_path / "dj_huey_panel-0.1.0b1.tar.gz"
    path.write_bytes(b"source artifact")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    metadata = {
        "urls": [
            {
                "filename": path.name,
                "digests": {"sha256": digest},
                "url": "https://test-files.pythonhosted.org/example.tar.gz",
            }
        ]
    }
    fetch = Mock(side_effect=[json.dumps(metadata).encode(), path.read_bytes(), b"signed provenance"])
    monkeypatch.setattr(checker, "read_url", fetch)
    parsed = object()
    parse = Mock(return_value=parsed)
    monkeypatch.setattr(checker, "Provenance", SimpleNamespace(model_validate_json=parse))
    verify = Mock()
    monkeypatch.setattr(checker, "verify_provenance", verify)
    checker.verify_distribution(path, "testpypi", publisher)
    parse.assert_called_once_with(b"signed provenance")
    verify.assert_called_once_with(parsed, Distribution.from_file(path), publisher)
    assert fetch.call_args_list[-1].args[0] == (
        "https://test.pypi.org/integrity/dj-huey-panel/0.1.0b1/dj_huey_panel-0.1.0b1.tar.gz/provenance"
    )


def test_index_visibility_lag_is_retried_with_a_bound(monkeypatch):
    missing = HTTPError("https://test.pypi.org", 404, "Not found", {}, None)
    fetch = Mock(side_effect=[missing] * 6)
    sleep = Mock()
    monkeypatch.setattr(checker, "urlopen", fetch)
    monkeypatch.setattr(checker.time, "sleep", sleep)
    with pytest.raises(HTTPError):
        checker.read_url("https://test.pypi.org")
    assert fetch.call_count == 6
    assert sleep.call_count == 5


def test_index_visibility_lag_can_recover(monkeypatch):
    missing = HTTPError("https://test.pypi.org", 404, "Not found", {}, None)
    fetch = Mock(side_effect=[missing, BytesIO(b"published")])
    monkeypatch.setattr(checker, "urlopen", fetch)
    monkeypatch.setattr(checker.time, "sleep", Mock())
    assert checker.read_url("https://test.pypi.org") == b"published"


def test_permanent_http_failures_are_not_retried(monkeypatch):
    fetch = Mock(side_effect=HTTPError("https://test.pypi.org", 403, "Forbidden", {}, None))
    monkeypatch.setattr(checker, "urlopen", fetch)
    with pytest.raises(HTTPError):
        checker.read_url("https://test.pypi.org")
    assert fetch.call_count == 1


@pytest.mark.parametrize(
    "names",
    [
        ["dj_huey_panel-0.1.0b1-py3-none-any.whl"],
        ["dj_huey_panel-0.1.0b1.tar.gz"],
        ["dj_huey_panel-0.1.0b1-py3-none-any.whl", "dj_huey_panel-0.1.0b2.tar.gz"],
        ["dj_huey_panel-0.1.0b1-py3-none-any.whl", "another-0.1.0b1.tar.gz"],
    ],
)
def test_rejects_incomplete_or_mixed_release(tmp_path, publisher, names):
    with pytest.raises(ValueError, match="both the checked|same project/version"):
        checker.verify_release([tmp_path / name for name in names], "testpypi", publisher)
