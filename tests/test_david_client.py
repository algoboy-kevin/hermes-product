"""HP-48: the david client -- typed failures, envelope quirks, no caching.

A fake ``david`` executable on PATH stands in for the real Go binary: the tests
exercise the real subprocess boundary, including a non-zero exit and a missing
executable, without needing david installed in CI.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

import david_client as dc

FAKE_DAVID = r'''#!/usr/bin/env python3
"""A tiny david stand-in driven by FAKE_DAVID_DATA (a JSON file)."""
import json, os, sys
from pathlib import Path

args = sys.argv[1:]
verb = args[0] if args else ""
data = json.loads(Path(os.environ["FAKE_DAVID_DATA"]).read_text())
calls = os.environ.get("FAKE_DAVID_CALLS")
if calls:
    with open(calls, "a") as handle:
        handle.write(json.dumps({"verb": verb, "args": args, "cwd": os.getcwd()}) + "\n")

def arg(name):
    return args[args.index(name) + 1] if name in args else None

if verb in data.get("exits", {}):
    print(json.dumps(data["exits"][verb]))
    sys.exit(data.get("exit_codes", {}).get(verb, 1))

body = {"command": verb}
body.update(data.get("envelopes", {}).get(verb, {}))
for field, verbs in data.get("omit", {}).items():
    if verb in verbs:
        body.pop(field, None)

if verb == "list":
    items = list(data.get("items", []))
    phase, state = arg("--phase"), arg("--state")
    if phase:
        items = [item for item in items if item.get("phase") == phase]
    if state:
        items = [item for item in items if item.get("status") == state]
    body["items"] = items
    body["count"] = len(items)

if verb == "show":
    ref = args[1] if len(args) > 1 else ""
    err = data.get("errors", {}).get(ref)
    if err:
        print(json.dumps({"schema": 1, "command": "show", "ok": False, "error": err}))
        sys.exit(1)
    body["ref"] = ref
    if "--body" in args:
        text = data.get("bodies", {}).get(ref, "")
        section = arg("--section")
        if section:
            marker = "## " + section
            found = None
            for chunk in text.split("\n## "):
                if chunk.startswith(section) or text.startswith(marker) and chunk == text.split(marker, 1)[-1]:
                    found = chunk
                    break
            if found is None and text.startswith(marker):
                found = text.split(marker, 1)[1]
            if found is None:
                print(json.dumps({"schema": 1, "command": "show", "ok": False,
                                  "error": {"code": "unresolved_section",
                                            "message": "unresolved section " + repr(section),
                                            "fix": "run david show REF --body"}}))
                sys.exit(1)
            text = "## " + found if not text.startswith(marker) else marker + found
        limit = arg("--max-chars")
        if limit:
            n = int(limit)
            if len(text) > n:
                text = text[:n] + "… truncated: " + str(n) + " of " + str(len(text)) + " chars\n"
        body["body"] = text
    else:
        body["item"] = {"kind": "R", "id": ref, "title": data.get("titles", {}).get(ref, ref),
                        "state": "done"}

print(json.dumps(body))
'''


def make_workspace(tmp_path: Path, *, slug: str = "shop", name: str = "Shop",
                   schema_version: int = 1, docs_root: str = "docs") -> Path:
    """A directory with a minimal david config, nested under tmp_path."""
    root = tmp_path / "repo"
    (root / ".david").mkdir(parents=True, exist_ok=True)
    (root / ".david" / "config.yaml").write_text(
        f"schema_version: {schema_version}\nslug: \"{slug}\"\nname: \"{name}\"\n"
        f"docs_root: \"{docs_root}\"\n",
        encoding="utf-8",
    )
    return root


def install_fake_david(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *,
                       config: dict | None = None) -> tuple[Path, Path]:
    """Put a fake ``david`` on PATH; return its data file and its call log."""
    config = config or {}
    bindir = tmp_path / "bin"
    bindir.mkdir(parents=True, exist_ok=True)
    script = bindir / "david"
    script.write_text(FAKE_DAVID, encoding="utf-8")
    script.chmod(0o755)
    data_file = tmp_path / "fake-david.json"
    data_file.write_text(json.dumps(config), encoding="utf-8")
    calls = tmp_path / "fake-david-calls.jsonl"
    monkeypatch.setenv("PATH", str(bindir) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("FAKE_DAVID_DATA", str(data_file))
    monkeypatch.setenv("FAKE_DAVID_CALLS", str(calls))
    return data_file, calls


def calls_of(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def sample_config() -> dict:
    return {
        "envelopes": {
            "status": {"schema": 1, "ok": True, "counts": [
                {"kind": "R", "total": 2, "states": [{"state": "draft", "count": 1},
                                                    {"state": "done", "count": 1}]},
            ]},
            "list": {"count": 0, "items": []},
            "graph": {"critical_path": [], "edges": [], "nodes": []},
        },
        "items": [],
        "bodies": {},
    }


# ---------------------------------------------------------------- discovery
def test_discover_walks_up_to_the_nearest_workspace(tmp_path: Path) -> None:
    root = make_workspace(tmp_path)
    nested = root / "docs" / "supporting"
    nested.mkdir(parents=True)
    found = dc.discover(nested)
    assert found.path == root
    assert (found.slug, found.name, found.schema, found.docs_root) == ("shop", "Shop", 1, "docs")


def test_discover_without_a_config_is_a_typed_error(tmp_path: Path) -> None:
    with pytest.raises(dc.NoWorkspace) as raised:
        dc.discover(tmp_path)
    assert raised.value.code == "no_workspace"


def test_discover_all_finds_workspaces_one_level_below_a_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_workspace(tmp_path)
    other = tmp_path / "other-repo"
    (other / ".david").mkdir(parents=True)
    (other / ".david" / "config.yaml").write_text(
        'schema_version: 1\nslug: "alpha"\nname: "Alpha"\n', encoding="utf-8")
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS", str(tmp_path))
    monkeypatch.delenv("DAVID_WORKSPACE", raising=False)
    assert [w.slug for w in dc.discover_all()] == ["alpha", "shop"]


def test_discover_all_honours_an_explicit_workspace(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_workspace(tmp_path, slug="explicit")
    monkeypatch.setenv("DAVID_WORKSPACE", str(root))
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS", str(tmp_path / "empty"))
    assert [w.slug for w in dc.discover_all()] == ["explicit"]


def test_newer_schema_is_refused_loudly(tmp_path: Path) -> None:
    root = make_workspace(tmp_path, schema_version=2)
    with pytest.raises(dc.SchemaTooNew) as raised:
        dc.read_workspace(root)
    assert raised.value.found == 2 and raised.value.supported == 1


def test_config_without_schema_version_is_not_a_workspace(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    (root / ".david").mkdir(parents=True)
    (root / ".david" / "config.yaml").write_text('slug: "shop"\n', encoding="utf-8")
    with pytest.raises(dc.NoWorkspace):
        dc.read_workspace(root)


# ------------------------------------------------------------------ client
def test_client_reads_a_schema_1_envelope(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_workspace(tmp_path)
    install_fake_david(tmp_path, monkeypatch, config=sample_config())
    payload = dc.DavidClient().status(dc.read_workspace(root))
    assert payload["schema"] == 1 and payload["ok"] is True
    assert payload["counts"][0]["total"] == 2


def test_client_accepts_an_envelope_without_schema_or_ok(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_workspace(tmp_path)
    install_fake_david(tmp_path, monkeypatch, config=sample_config())
    payload = dc.DavidClient().list(dc.read_workspace(root))
    assert "schema" not in payload and "ok" not in payload
    assert payload["command"] == "list"


def test_ok_false_is_a_david_error_with_the_fix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_workspace(tmp_path)
    install_fake_david(tmp_path, monkeypatch, config={
        "envelopes": {"status": {"schema": 1, "ok": False, "error": {
            "code": "broken_workspace", "message": "index is stale", "fix": "run david init",
        }}},
    })
    with pytest.raises(dc.DavidError) as raised:
        dc.DavidClient().status(dc.read_workspace(root))
    assert raised.value.code == "broken_workspace"
    assert raised.value.message == "index is stale"
    assert raised.value.fix == "run david init"


def test_nonzero_exit_preserves_the_envelope(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_workspace(tmp_path)
    install_fake_david(tmp_path, monkeypatch, config={
        "exits": {"graph": {"schema": 1, "ok": False, "error": {
            "code": "unresolved_ref", "message": "no such item", "fix": "run david list",
        }}},
        "exit_codes": {"graph": 1},
    })
    with pytest.raises(dc.DavidError) as raised:
        dc.DavidClient().graph(dc.read_workspace(root))
    assert raised.value.code == "unresolved_ref" and raised.value.exit_code == 1


def test_missing_executable_is_david_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_workspace(tmp_path)
    empty = tmp_path / "no-david-here"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    with pytest.raises(dc.DavidMissing) as raised:
        dc.DavidClient().status(dc.read_workspace(root))
    assert "install david" in str(raised.value)


def test_bad_json_is_a_typed_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = make_workspace(tmp_path)
    install_fake_david(tmp_path, monkeypatch, config={})
    monkeypatch.setenv("FAKE_DAVID_DATA", str(tmp_path / "missing.json"))
    # the fake exits non-zero with an empty stdout; that is still a DavidError
    with pytest.raises(dc.DavidError):
        dc.DavidClient().status(dc.read_workspace(root))


def test_show_body_passes_section_and_max_chars(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_workspace(tmp_path)
    _, calls = install_fake_david(tmp_path, monkeypatch, config={
        "bodies": {"S1": "# S1\n\n## Parity\n\nlive rows.\n\n## Limits\n\nnone.\n"},
    })
    payload = dc.DavidClient().show_body(dc.read_workspace(root), "S1",
                                         section="Parity", max_chars=10)
    assert payload["body"].startswith("## Parity")
    assert "truncated" in payload["body"]
    call = calls_of(calls)[0]
    assert call["args"] == ["show", "S1", "--body", "--section", "Parity", "--max-chars", "10", "--json"]
    assert call["cwd"] == str(root)


def test_newer_david_schema_on_the_wire_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_workspace(tmp_path)
    install_fake_david(tmp_path, monkeypatch, config={
        "envelopes": {"status": {"schema": 2, "ok": True}},
    })
    with pytest.raises(dc.SchemaTooNew) as raised:
        dc.DavidClient().status(dc.read_workspace(root))
    assert raised.value.found == 2


def test_nothing_is_cached_between_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = make_workspace(tmp_path)
    _, calls = install_fake_david(tmp_path, monkeypatch, config=sample_config())
    client = dc.DavidClient()
    client.list(dc.read_workspace(root))
    client.list(dc.read_workspace(root))
    assert len(calls_of(calls)) == 2


def test_timeout_is_a_typed_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def timeout(*_args, **_kwargs):
        raise subprocess.TimeoutExpired(cmd="david status", timeout=1)

    monkeypatch.setattr(dc.subprocess, "run", timeout)
    with pytest.raises(dc.DavidError) as raised:
        dc.DavidClient(timeout=1).run("/tmp", "status")
    assert raised.value.code == "timeout"


# ---------------------------------------------- HP-54: defaults and path tokens
def _workspace_at(parent: Path, name: str, slug: str, *, schema: int = 1) -> Path:
    root = parent / name
    (root / ".david").mkdir(parents=True)
    (root / ".david" / "config.yaml").write_text(
        f'schema_version: {schema}\nslug: "{slug}"\nname: "{slug}"\n', encoding="utf-8")
    return root


def test_default_roots_are_cwd_git_root_and_github(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    (home / "Documents" / "Github").mkdir(parents=True)
    cwd = tmp_path / "elsewhere"
    cwd.mkdir()
    gitroot = tmp_path / "gitroot"
    github = home / "Documents" / "Github"
    _workspace_at(github, "gh-repo", "gh")
    _workspace_at(cwd, "local-repo", "local")
    _workspace_at(gitroot, "git-repo", "git")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("DAVID_WORKSPACE", raising=False)
    monkeypatch.delenv("HERMES_PRODUCT_WORKSPACE_ROOTS", raising=False)
    monkeypatch.setattr(dc, "_git_root", lambda _start: gitroot)
    monkeypatch.chdir(cwd)
    assert dc.default_roots() == [cwd, gitroot, github]
    assert [w.slug for w in dc.discover_all()] == ["gh", "git", "local"]


def test_absent_github_folder_is_skipped_silently(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    home.mkdir()
    cwd = tmp_path / "work"
    cwd.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(dc, "_git_root", lambda _start: None)
    monkeypatch.chdir(cwd)
    assert dc.default_roots() == [cwd]
    assert dc.discover_all() == []


def test_discovery_never_follows_symlinks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    roots = tmp_path / "roots"
    roots.mkdir()
    _workspace_at(roots, "real", "real")
    outside = _workspace_at(tmp_path, "outside", "linked")
    (roots / "linked").symlink_to(outside, target_is_directory=True)
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS", str(roots))
    monkeypatch.delenv("DAVID_WORKSPACE", raising=False)
    assert [w.slug for w in dc.discover_all()] == ["real"]


def test_unreadable_root_is_skipped_not_raised(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    locked = tmp_path / "locked"
    locked.mkdir()
    good = _workspace_at(tmp_path, "good", "good")
    real_iterdir = Path.iterdir

    def iterdir(self: Path):
        if self == locked:
            raise PermissionError("cannot list that root")
        return real_iterdir(self)

    monkeypatch.setattr(Path, "iterdir", iterdir)
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS",
                       os.pathsep.join([str(locked), str(tmp_path)]))
    monkeypatch.delenv("DAVID_WORKSPACE", raising=False)
    assert [w.slug for w in dc.discover_all()] == ["good"]
    assert good.is_dir()


def test_broken_workspace_is_not_offered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    roots = tmp_path / "roots"
    roots.mkdir()
    broken = roots / "broken"
    (broken / ".david").mkdir(parents=True)
    (broken / ".david" / "config.yaml").write_text('slug: "broken"\n', encoding="utf-8")
    _workspace_at(roots, "good", "good")
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS", str(roots))
    monkeypatch.delenv("DAVID_WORKSPACE", raising=False)
    assert [w.slug for w in dc.discover_all()] == ["good"]


def test_newer_schema_among_candidates_is_still_refused_loudly(tmp_path: Path) -> None:
    roots = tmp_path / "roots"
    roots.mkdir()
    _workspace_at(roots, "good", "good")
    _workspace_at(roots, "future", "future", schema=2)
    with pytest.raises(dc.SchemaTooNew) as raised:
        dc.discover_all([roots])
    assert raised.value.found == 2


def test_discovery_does_not_cache_a_removed_workspace(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _workspace_at(tmp_path, "repo", "shop")
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS", str(tmp_path))
    monkeypatch.delenv("DAVID_WORKSPACE", raising=False)
    assert len(dc.discover_all()) == 1
    (root / ".david" / "config.yaml").unlink()
    assert dc.discover_all() == []


def test_explicit_path_slug_round_trips_without_server_state(tmp_path: Path) -> None:
    root = tmp_path / "repo with spaces"
    token = dc.workspace_slug(root)
    assert token.startswith("path-") and "/" not in token
    assert dc.slug_path(token) == root.resolve()
    assert dc.slug_path("shop") is None
    assert dc.slug_path("path-!!!") is None


def test_no_workspace_error_names_the_exact_command(tmp_path: Path) -> None:
    with pytest.raises(dc.NoWorkspace) as raised:
        dc.read_workspace(tmp_path / "plain")
    assert "david init" in str(raised.value)
    assert raised.value.fix.endswith("david init")
