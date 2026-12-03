"""Bump pinned `uses:` GitHub Actions versions to their latest release tag.

Scans `.github/workflows/` for numeric `uses: owner/repo@version` refs and
updates them to the highest stable numeric tag. SHA pins, named channels,
local (`./`) references, and `docker://` references are preserved.

Run from the repository root, manually or through
`.github/workflows/pre-commit-autoupdate.yml`.
"""

from __future__ import annotations

import json
import logging
import os
import re
import urllib.request
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

USES_RE = re.compile(
    r"^\s*(?:-\s*)?uses:\s*(?P<quote>['\"]?)(?P<repo>[\w.-]+/[\w.-]+)(?:/[\w.-]+)*@"
    r"(?P<ref>[^\s'\"#]+)(?P=quote)\s*(?:#.*)?$"
)
VERSION_RE = re.compile(r"v?\d+(?:\.\d+){0,2}$")
TARGET_DIRS = [Path(".github/workflows")]


def version_tuple(ref: str) -> tuple[int, ...] | None:
    """Return a normalized numeric version, or None for an immutable/channel ref."""
    if re.fullmatch(r"[0-9a-fA-F]{40}", ref) or not VERSION_RE.fullmatch(ref):
        return None
    parts = tuple(int(part) for part in ref.removeprefix("v").split("."))
    return parts + (0,) * (3 - len(parts))


def find_workflow_files() -> list[Path]:
    """Return YAML files directly under the repository's workflow directories."""
    files = []
    for directory in TARGET_DIRS:
        if not directory.is_dir():
            continue
        files.extend(sorted(p for p in directory.iterdir() if p.is_file() and p.suffix in {".yml", ".yaml"}))
    return files


def find_pinned_repos(files: list[Path]) -> set[str]:
    """Return repositories whose numeric Action refs are eligible for updates."""
    repos: set[str] = set()
    for file in files:
        for line in file.read_text(encoding="utf-8").splitlines():
            match = USES_RE.match(line)
            if match is None or match.group("repo").startswith("./") or version_tuple(match.group("ref")) is None:
                continue
            repos.add(match.group("repo"))
    return repos


def fetch_tags(repo: str, token: str | None) -> list[str]:
    """Fetch all tag names for a GitHub repo, following pagination."""
    tags: list[str] = []
    url = f"https://api.github.com/repos/{repo}/tags?per_page=100"
    while url:
        request = urllib.request.Request(url)
        request.add_header("Accept", "application/vnd.github+json")
        if token:
            request.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(request, timeout=30) as response:
            tags.extend(entry["name"] for entry in json.load(response))
            link_header = response.headers.get("Link", "")
        url = ""
        for link in link_header.split(","):
            if 'rel="next"' in link:
                url = link.split(";")[0].strip().strip("<>")
    return tags


def highest_semver_tag(tags: list[str]) -> str | None:
    """Return the highest stable numeric tag, preferring a full version on ties."""
    best: tuple[tuple[int, ...], int, str] | None = None
    for tag in tags:
        version = version_tuple(tag)
        if version is None:
            continue
        candidate = (version, len(tag.removeprefix("v").split(".")), tag)
        if best is None or candidate > best:
            best = candidate
    return best[2] if best else None


def latest_versions(repos: set[str], token: str | None) -> dict[str, str]:
    """Resolve each repo's highest semver tag, skipping any with none found."""
    latest: dict[str, str] = {}
    for repo in sorted(repos):
        tag = highest_semver_tag(fetch_tags(repo, token))
        if tag is not None:
            latest[repo] = tag
        else:
            logger.warning("no semver tags found for %s, leaving as-is", repo)
    return latest


def update_files(files: list[Path], latest: dict[str, str]) -> None:
    """Upgrade eligible refs without downgrading or altering quotes/comments."""
    for file in files:
        lines = file.read_text(encoding="utf-8").splitlines()
        changed = False
        for index, line in enumerate(lines):
            match = USES_RE.match(line)
            if match is None or match.group("repo").startswith("./"):
                continue
            current_version = version_tuple(match.group("ref"))
            if current_version is None:
                continue
            repo = match.group("repo")
            new_ref = latest.get(repo)
            if new_ref is None or new_ref == match.group("ref"):
                continue
            new_version = version_tuple(new_ref)
            if new_version is None or new_version < current_version:
                continue
            logger.info("%s: %s@%s -> %s", file, repo, match.group("ref"), new_ref)
            lines[index] = f"{line[: match.start('ref')]}{new_ref}{line[match.end('ref') :]}"
            changed = True
        if changed:
            file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """Upgrade numeric Action refs using the optional GITHUB_TOKEN for API calls."""
    token = os.environ.get("GITHUB_TOKEN")
    files = find_workflow_files()
    repos = find_pinned_repos(files)
    latest = latest_versions(repos, token)
    update_files(files, latest)


if __name__ == "__main__":
    main()
