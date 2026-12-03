"""Download a TestPyPI wheel and verify it matches the checked build artifact."""

import argparse
import hashlib
import shutil
import subprocess
import sys
import time
import zipfile
from email.parser import BytesParser
from pathlib import Path
from tempfile import TemporaryDirectory


def download_verified(wheel: Path, output_dir: Path) -> Path:
    """Download the exact version without dependencies and enforce artifact identity."""
    with zipfile.ZipFile(wheel) as archive:
        names = [name for name in archive.namelist() if name.endswith(".dist-info/METADATA")]
        if len(names) != 1:
            raise ValueError("Expected exactly one distribution metadata file")
        metadata = BytesParser().parsebytes(archive.read(names[0]))
    requirement = f"{metadata['Name']}=={metadata['Version']}"
    with TemporaryDirectory(prefix="dj-huey-panel-testpypi-") as temporary:
        destination = Path(temporary)
        command = [
            sys.executable,
            "-m",
            "pip",
            "--isolated",
            "download",
            "--disable-pip-version-check",
            "--no-cache-dir",
            "--no-deps",
            "--only-binary=:all:",
            "--index-url",
            "https://test.pypi.org/simple/",
            "--timeout",
            "15",
            "--retries",
            "1",
            "--dest",
            str(destination),
            requirement,
        ]
        # The index may briefly lag a successful upload.
        for attempt in range(6):
            result = subprocess.run(command, check=False, timeout=90)
            if result.returncode == 0:
                break
            if attempt == 5:
                raise RuntimeError("TestPyPI wheel is unavailable after six download attempts")
            time.sleep(10)
        downloaded = destination / wheel.name
        if not downloaded.is_file():
            raise ValueError(f"TestPyPI did not return the expected wheel {wheel.name}")
        if hashlib.sha256(downloaded.read_bytes()).digest() != hashlib.sha256(wheel.read_bytes()).digest():
            raise ValueError("TestPyPI wheel SHA-256 does not match the checked build artifact")
        output_dir.mkdir(parents=True, exist_ok=True)
        verified = output_dir / wheel.name
        if verified.exists():
            raise FileExistsError(f"Refusing to overwrite {verified}")
        shutil.copyfile(downloaded, verified)
    return verified


def main() -> None:
    """Download and validate the candidate supplied on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path, help="Original wheel from the checked release-dists artifact")
    parser.add_argument("--output-dir", type=Path, required=True, help="Destination for the verified TestPyPI wheel")
    args = parser.parse_args()
    verified = download_verified(args.wheel.resolve(strict=True), args.output_dir)
    print(f"TestPyPI wheel matches the checked artifact: {verified}")


if __name__ == "__main__":
    main()
