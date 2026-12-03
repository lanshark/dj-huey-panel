"""Integrity and index-isolation checks for the TestPyPI rehearsal."""

import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from tools.check_testpypi import download_verified


@pytest.fixture
def candidate(tmp_path):
    wheel = tmp_path / "dj_huey_panel-0.1.0b1-py3-none-any.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr(
            "dj_huey_panel-0.1.0b1.dist-info/METADATA",
            "Metadata-Version: 2.4\nName: dj-huey-panel\nVersion: 0.1.0b1\n\n",
        )
    return wheel


@pytest.mark.parametrize("modified", [False, True])
def test_download_verifies_exact_artifact_without_test_index_dependencies(candidate, tmp_path, monkeypatch, modified):
    def download(command, **kwargs):
        assert "--no-deps" in command
        assert "--no-cache-dir" in command
        assert command[command.index("--index-url") + 1] == "https://test.pypi.org/simple/"
        assert command[-1] == "dj-huey-panel==0.1.0b1"
        destination = Path(command[command.index("--dest") + 1]) / candidate.name
        shutil.copyfile(candidate, destination)
        if modified:
            with destination.open("ab") as stream:
                stream.write(b"different published build")
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr("tools.check_testpypi.subprocess.run", download)
    output = tmp_path / "verified"
    if modified:
        with pytest.raises(ValueError, match="SHA-256"):
            download_verified(candidate, output)
        assert not output.exists()
    else:
        verified = download_verified(candidate, output)
        assert verified.read_bytes() == candidate.read_bytes()


def test_download_retries_index_visibility_lag(candidate, tmp_path, monkeypatch):
    calls = []
    sleeps = []

    def download(command, **kwargs):
        calls.append(command)
        if len(calls) == 1:
            return subprocess.CompletedProcess(command, 1)
        shutil.copyfile(candidate, Path(command[command.index("--dest") + 1]) / candidate.name)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr("tools.check_testpypi.subprocess.run", download)
    monkeypatch.setattr("tools.check_testpypi.time.sleep", sleeps.append)
    assert download_verified(candidate, tmp_path / "verified").is_file()
    assert len(calls) == 2 and sleeps == [10]
