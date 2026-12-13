"""Install a built wheel into clean environments and smoke-test both integrations."""

import argparse
import os
import shutil
import subprocess
import venv
import zipfile
from email.parser import Parser
from pathlib import Path
from tempfile import TemporaryDirectory

from packaging.version import Version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("--django", help="Optional Django requirement, e.g. Django~=5.2.0")
    parser.add_argument("--huey", help="Optional Huey requirement, e.g. huey~=2.6.0 or huey>=3,<4")
    parser.add_argument("--release-tag", default="", help="Require a matching version, optionally prefixed by v")
    args = parser.parse_args()
    wheel = args.wheel.resolve(strict=True)
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        metadata_names = [name for name in names if name.endswith(".dist-info/METADATA")]
        if len(metadata_names) != 1:
            parser.error("Wheel must contain exactly one distribution metadata file")
        metadata_name = metadata_names[0]
        allowed_roots = {"dj_huey_panel", metadata_name.split("/")[0]}
        unexpected_roots = {name.split("/")[0] for name in names} - allowed_roots
        if unexpected_roots:
            parser.error(f"Wheel contains unexpected top-level entries: {', '.join(sorted(unexpected_roots))}")
        metadata = Parser().parsestr(archive.read(metadata_name).decode())
    if args.release_tag and Version(args.release_tag.removeprefix("v")) != Version(metadata["Version"]):
        parser.error(f"Release tag {args.release_tag!r} does not match wheel version {metadata['Version']!r}")

    env = {key: value for key, value in os.environ.items() if not key.startswith("PIP_")}
    env.update(PYTHONDONTWRITEBYTECODE="1", PIP_CONFIG_FILE=os.devnull)
    for name in ("PYTHONPATH", "PYTHONHOME", "DJANGO_SETTINGS_MODULE"):
        env.pop(name, None)
    with TemporaryDirectory(prefix="dj-huey-panel-wheel-") as temporary:
        root = Path(temporary)
        working = root / "application"
        working.mkdir()
        script = working / "wheel_smoke.py"
        shutil.copyfile(Path(__file__).with_name("wheel_smoke.py"), script)
        for integration in ("native", "named"):
            destination = root / integration
            venv.EnvBuilder(with_pip=True).create(destination)
            python = destination / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            requirement = str(wheel) + ("[django-huey]" if integration == "named" else "")
            requirements = [requirement] + [value for value in (args.django, args.huey) if value]
            subprocess.run(
                [
                    str(python),
                    "-m",
                    "pip",
                    "--isolated",
                    "install",
                    "--disable-pip-version-check",
                    "--no-cache-dir",
                    "--index-url",
                    "https://pypi.org/simple/",
                    *requirements,
                ],
                cwd=working,
                env=env,
                check=True,
            )
            subprocess.run([str(python), "-m", "pip", "--isolated", "check"], cwd=working, env=env, check=True)
            subprocess.run([str(python), str(script), integration], cwd=working, env=env, check=True)


if __name__ == "__main__":
    main()
