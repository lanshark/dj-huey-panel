"""Verify published distribution bytes and PyPI publish attestations."""

import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import urlopen

from packaging.utils import parse_sdist_filename, parse_wheel_filename
from pypi_attestations import Distribution, GitHubPublisher, Provenance

INDEXES = {"pypi": "https://pypi.org", "testpypi": "https://test.pypi.org"}
PUBLISH_PREDICATE = "https://docs.pypi.org/attestations/publish/v1"


def read_url(url: str) -> bytes:
    """Read index data, allowing bounded retries for publication visibility lag."""
    for attempt in range(6):
        try:
            with urlopen(url, timeout=20) as response:
                return response.read()
        except HTTPError as error:
            if error.code not in {404, 408, 429, 500, 502, 503, 504} or attempt == 5:
                raise
        except (URLError, TimeoutError):
            if attempt == 5:
                raise
        time.sleep(10)
    raise RuntimeError(f"Unable to read {url}")


def release_identity(path: Path) -> tuple[str, str]:
    """Parse the project and version from a Hatch distribution filename."""
    if path.name.endswith(".whl"):
        name, version, _, _ = parse_wheel_filename(path.name)
    elif path.name.endswith(".tar.gz"):
        name, version = parse_sdist_filename(path.name)
    else:
        raise ValueError(f"Unsupported distribution: {path.name}")
    return str(name), str(version)


def verify_provenance(provenance: Provenance, dist: Distribution, publisher: GitHubPublisher) -> None:
    """Require a cryptographically valid publish attestation from the expected publisher."""
    matched = False
    for bundle in provenance.attestation_bundles:
        # Environment is index metadata; the verifier checks signed repo/workflow claims.
        if bundle.publisher != publisher:
            continue
        for attestation in bundle.attestations:
            predicate, _ = attestation.verify(identity=publisher, dist=dist)
            if predicate == PUBLISH_PREDICATE:
                matched = True
    if not matched:
        raise ValueError(f"No verified PyPI publish attestation from {publisher} for {dist.name}")


def verify_distribution(path: Path, index: str, publisher: GitHubPublisher) -> None:
    """Compare uploaded bytes with a checked artifact and verify its signed provenance."""
    dist = Distribution.from_file(path)
    project, version = (quote(part, safe="") for part in release_identity(path))
    base = INDEXES[index]
    metadata = json.loads(read_url(f"{base}/pypi/{project}/{version}/json"))
    files = [file for file in metadata["urls"] if file["filename"] == path.name]
    if len(files) != 1:
        raise ValueError(f"Expected one published file named {path.name} on {index}")
    published = files[0]
    if published["digests"]["sha256"] != dist.digest:
        raise ValueError(f"Published metadata SHA-256 differs from checked artifact: {path.name}")
    if hashlib.sha256(read_url(published["url"])).hexdigest() != dist.digest:
        raise ValueError(f"Published file SHA-256 differs from checked artifact: {path.name}")
    filename = quote(path.name, safe="")
    provenance = Provenance.model_validate_json(read_url(f"{base}/integrity/{project}/{version}/{filename}/provenance"))
    verify_provenance(provenance, dist, publisher)


def verify_release(paths: list[Path], index: str, publisher: GitHubPublisher) -> None:
    """Verify a complete checked release, refusing missing or mixed distributions."""
    if not any(path.name.endswith(".whl") for path in paths) or not any(
        path.name.endswith(".tar.gz") for path in paths
    ):
        raise ValueError("Provide both the checked wheel and source archive")
    if len({path.name for path in paths}) != len(paths) or len({release_identity(path) for path in paths}) != 1:
        raise ValueError("Distributions must have unique filenames and the same project/version")
    for path in paths:
        verify_distribution(path, index, publisher)
        print(f"Verified {index} bytes and publish attestation: {path.name}")


def main() -> None:
    """Verify checked release artifacts against an explicitly selected publishing identity."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distributions", type=Path, nargs="+", help="Checked wheel and source archive")
    parser.add_argument("--index", choices=INDEXES, required=True)
    parser.add_argument("--repository", required=True, help="Expected GitHub owner/repository")
    parser.add_argument("--workflow", required=True, help="Expected publishing workflow filename")
    parser.add_argument("--environment", required=True, help="Expected publisher environment reported by the index")
    args = parser.parse_args()
    publisher = GitHubPublisher(repository=args.repository, workflow=args.workflow, environment=args.environment)
    verify_release([path.resolve(strict=True) for path in args.distributions], args.index, publisher)


if __name__ == "__main__":
    main()
