"""Integrity, index isolation, and failure propagation for published-wheel checks."""

import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from tools import check_testpypi, check_wheel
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
@pytest.mark.parametrize("index", ["pypi", "testpypi"])
def test_download_verifies_exact_artifact_without_index_dependencies(candidate, tmp_path, monkeypatch, modified, index):
    monkeypatch.setenv("PIP_EXTRA_INDEX_URL", "https://unwanted.example/simple/")
    monkeypatch.setenv("PIP_CONFIG_FILE", "/unwanted/pip.conf")

    def download(command, **kwargs):
        assert "--no-deps" in command
        assert "--no-cache-dir" in command
        assert command[command.index("--index-url") + 1] == check_testpypi.INDEXES[index]
        assert kwargs["env"]["PIP_CONFIG_FILE"] == os.devnull
        assert "PIP_EXTRA_INDEX_URL" not in kwargs["env"]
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
            download_verified(candidate, output, index=index)
        assert not output.exists()
    else:
        verified = download_verified(candidate, output, index=index)
        assert verified.read_bytes() == candidate.read_bytes()


def test_download_retries_index_visibility_lag(candidate, tmp_path, monkeypatch):
    calls = []
    sleeps = []

    def download(command, **kwargs):
        assert command[command.index("--index-url") + 1] == "https://test.pypi.org/simple/"
        calls.append(command)
        if len(calls) == 1:
            return subprocess.CompletedProcess(command, 1)
        shutil.copyfile(candidate, Path(command[command.index("--dest") + 1]) / candidate.name)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr("tools.check_testpypi.subprocess.run", download)
    monkeypatch.setattr("tools.check_testpypi.time.sleep", sleeps.append)
    assert download_verified(candidate, tmp_path / "verified").is_file()
    assert len(calls) == 2 and sleeps == [10]


def test_download_exhaustion_fails_without_creating_verified_output(candidate, tmp_path, monkeypatch):
    calls = []

    def unavailable(command, **kwargs):
        calls.append(command)
        return subprocess.CompletedProcess(command, 1)

    monkeypatch.setattr(check_testpypi.subprocess, "run", unavailable)
    monkeypatch.setattr(check_testpypi.time, "sleep", lambda seconds: None)
    output = tmp_path / "verified"
    with pytest.raises(RuntimeError, match="pypi wheel is unavailable"):
        download_verified(candidate, output, index="pypi")
    assert len(calls) == 6
    assert not output.exists()


def test_download_cli_forwards_the_selected_production_index(candidate, tmp_path, monkeypatch):
    calls = []

    def download(wheel, output_dir, *, index):
        calls.append((wheel, output_dir, index))
        return candidate

    output = tmp_path / "verified"
    monkeypatch.setattr(check_testpypi, "download_verified", download)
    monkeypatch.setattr(
        sys, "argv", ["check_testpypi.py", str(candidate), "--index", "pypi", "--output-dir", str(output)]
    )
    check_testpypi.main()
    assert calls == [(candidate.resolve(), output, "pypi")]


@pytest.mark.parametrize("huey", ["huey~=2.6.0", "huey>=3,<4"])
def test_clean_installs_use_pypi_and_check_dependencies_before_smoke(candidate, monkeypatch, huey):
    monkeypatch.setenv("PIP_EXTRA_INDEX_URL", "https://unwanted.example/simple/")
    monkeypatch.setenv("PIP_NO_INDEX", "1")
    monkeypatch.setenv("PYTHONPATH", "/unwanted/source")
    monkeypatch.setenv("DJANGO_SETTINGS_MODULE", "unwanted.settings")
    destinations = []
    commands = []
    monkeypatch.setattr(check_wheel.venv.EnvBuilder, "create", lambda self, path: destinations.append(path))

    def run(command, **kwargs):
        commands.append(command)
        assert kwargs["check"] is True
        assert kwargs["cwd"] != Path.cwd()
        env = kwargs["env"]
        assert env["PIP_CONFIG_FILE"] == os.devnull
        assert not {"PIP_EXTRA_INDEX_URL", "PIP_NO_INDEX", "PYTHONPATH", "DJANGO_SETTINGS_MODULE"} & env.keys()
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(check_wheel.subprocess, "run", run)
    monkeypatch.setattr(sys, "argv", ["check_wheel.py", str(candidate), "--huey", huey])
    check_wheel.main()
    assert [path.name for path in destinations] == ["native", "named"]
    assert len(commands) == 6
    for offset, integration in [(0, "native"), (3, "named")]:
        install, consistency, smoke = commands[offset : offset + 3]
        assert "--isolated" in install and "--no-cache-dir" in install
        assert install[install.index("--index-url") + 1] == "https://pypi.org/simple/"
        assert huey in install
        assert str(candidate) + ("[django-huey]" if integration == "named" else "") in install
        assert consistency[1:] == ["-m", "pip", "--isolated", "check"]
        assert smoke[-1] == integration
    assert destinations[0] != destinations[1]


@pytest.mark.parametrize("failure_stage", ["install", "check", "smoke"])
def test_install_dependency_and_smoke_failures_stop_verification(candidate, monkeypatch, failure_stage):
    destinations = []
    monkeypatch.setattr(check_wheel.venv.EnvBuilder, "create", lambda self, path: destinations.append(path))

    def fail(command, **kwargs):
        stage = "install" if "install" in command else "check" if command[-1] == "check" else "smoke"
        if stage == failure_stage:
            raise subprocess.CalledProcessError(1, command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(check_wheel.subprocess, "run", fail)
    monkeypatch.setattr(sys, "argv", ["check_wheel.py", str(candidate)])
    with pytest.raises(subprocess.CalledProcessError):
        check_wheel.main()
    assert [path.name for path in destinations] == ["native"]
