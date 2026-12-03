"""Regression checks for safe maintenance updates, without GitHub requests."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / ".github/scripts/update_action_pins.py"
SPEC = importlib.util.spec_from_file_location("action_pin_updater", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
updater = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(updater)


@pytest.mark.parametrize(
    ("tags", "expected"),
    [
        (["v1.9.0", "v1.10.0", "v2.0.0-rc1", "release/v2"], "v1.10.0"),
        (["v2", "v2.0", "v2.0.0"], "v2.0.0"),
        (["release/v1", "main", "v3.0.0-beta.1", "0" * 40], None),
    ],
)
def test_highest_version_uses_stable_tags_and_prefers_full_pins(tags, expected):
    assert updater.highest_semver_tag(tags) == expected


def test_update_preserves_sha_channels_quotes_comments_and_local_refs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / ".github/workflows"
    directory.mkdir(parents=True)
    workflow = directory / "checks.yml"
    original = (
        "steps:\n"
        "  - uses: actions/checkout@v4 # keep comment\n"
        "  - uses: 'actions/setup-python@v5' # keep quotes\n"
        '  - uses: "owner/action/subdir@v1" # action subpath\n'
        "  - uses: pypa/gh-action-pypi-publish@release/v1\n"
        f"  - uses: owner/pinned@{'a' * 40}\n"
        f"  - uses: owner/numeric-sha@{'0' * 40}\n"
        "  - uses: ./.github/workflows/checks.yml\n"
        "  - uses: ./local-action@v1\n"
        "  - uses: docker://alpine:3\n"
    )
    workflow.write_text(original)
    notes = directory / "notes.txt"
    notes.write_text("uses: other/unrelated@v1\n")
    other = tmp_path / "docs/example.yml"
    other.parent.mkdir()
    other.write_text("uses: other/unrelated@v1\n")
    fetched = set()

    def tags(repo, token):
        fetched.add(repo)
        return ["v6", "v6.1.0", "v7.0.0-beta.1"]

    monkeypatch.setattr(updater, "fetch_tags", tags)
    updater.main()
    assert fetched == {"actions/checkout", "actions/setup-python", "owner/action"}
    expected = original.replace("@v4 #", "@v6.1.0 #").replace("@v5'", "@v6.1.0'").replace('@v1"', '@v6.1.0"')
    assert workflow.read_text() == expected
    assert notes.read_text() == other.read_text() == "uses: other/unrelated@v1\n"


def test_updates_never_downgrade_or_replace_existing_sha_and_channel_refs(tmp_path):
    workflow = tmp_path / "publish.yaml"
    original = (
        f"uses: actions/checkout@v9\nuses: pypa/gh-action-pypi-publish@release/v1\nuses: owner/pinned@{'0' * 40}\n"
    )
    workflow.write_text(original)
    updater.update_files(
        [workflow],
        {"actions/checkout": "v8.9.0", "pypa/gh-action-pypi-publish": "v2.0.0", "owner/pinned": "v2.0.0"},
    )
    assert workflow.read_text() == original
