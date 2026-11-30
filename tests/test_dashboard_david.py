"""HP-48: the dashboard routes read david, and refuse to write.

The fake david from test_david_client is installed on PATH; the API is loaded
the same way the Hermes server loads it (by file path, with foreign top-level
module names present in sys.modules).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from test_david_client import (  # noqa: E402
    calls_of, install_fake_david, make_workspace, sample_config,
)

import david_client as dc  # noqa: E402

API_FILE = Path(__file__).resolve().parent.parent / "dashboard" / "plugin_api.py"
MANIFEST_FILE = Path(__file__).resolve().parent.parent / "plugin.yaml"
LONG_STATEMENT = (
    "A buyer can pay by card at checkout so that the order is placed immediately, "
    "with a receipt by email and a retry path for a declined card, and a clear "
    "audit line for support to read afterwards."
)
PAGE_BODY = "# Contract\n\nIntro line.\n\n## Parity\n\nLive rows equal repo rows.\n\n## Limits\n\nNone.\n"


def _client() -> TestClient:
    spec = importlib.util.spec_from_file_location("product_david_api_under_test", API_FILE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module       # pydantic resolves body models by module
    spec.loader.exec_module(module)
    app = FastAPI()
    app.include_router(module.router)
    return TestClient(app)


def _manifest_version() -> str:
    for line in MANIFEST_FILE.read_text().splitlines():
        if line.startswith("version:"):
            return line.split(":", 1)[1].strip()
    raise AssertionError("plugin.yaml carries no version line")


def items() -> list[dict]:
    return [
        {"ref": "R1", "id": 1, "kind": "requirement", "title": "Pay by card",
         "statement": LONG_STATEMENT, "priority": "must", "phase": "mvp", "status": "draft",
         "body_chars": 0, "links": {"features": ["F1"], "specs": ["S1", "S2"],
                                    "criteria": ["R1.1", "R1.2"],
                                    "criteria_passed": 1, "criteria_total": 2}},
        {"ref": "R2", "id": 2, "kind": "requirement", "title": "Refund a card",
         "statement": "A buyer can be refunded", "status": "done", "body_chars": 0,
         "links": {"features": [], "specs": [], "criteria": [],
                   "criteria_passed": 0, "criteria_total": 0}},
        {"ref": "R1.1", "id": 1, "kind": "criterion",
         "statement": "Given a card, then it is charged", "status": "failed",
         "links": {"requirements": ["R1"]}, "body_chars": 0},
        {"ref": "R1.2", "id": 2, "kind": "criterion",
         "statement": "Given a decline, then retry", "status": "waived",
         "links": {"requirements": ["R1"]}, "body_chars": 0},
        {"ref": "F1", "id": 1, "kind": "feature", "title": "Stripe", "layer": "core",
         "statement": "Card payments through Stripe", "status": "planned", "body_chars": 63,
         "links": {"needs": [], "requirements": ["R1", "R2"], "specs": ["S1"]}},
        {"ref": "F2", "id": 2, "kind": "feature", "title": "Mobile pay", "layer": "growth",
         "statement": "", "status": "shipped", "body_chars": 0,
         "links": {"needs": ["F1"], "requirements": ["R1"], "specs": []}},
        {"ref": "S1", "id": 1, "kind": "spec", "title": "Payments",
         "statement": "How a card is charged.", "status": "implemented", "body_chars": len(PAGE_BODY),
         "links": {"requirements": ["R1", "R2"], "features": ["F1", "F2"]}},
        {"ref": "S2", "id": 2, "kind": "spec", "title": "Saved cards",
         "statement": "Store a token, never the PAN", "status": "draft", "body_chars": 0,
         "links": {"requirements": ["R1"], "features": []}},
        {"ref": "DOC1", "id": 1, "kind": "document", "doc_kind": "design",
         "title": "Webhook flow", "statement": "How webhooks are processed.",
         "status": "current", "body_chars": 19, "links": {}},
        {"ref": "DOC2", "id": 2, "kind": "document", "doc_kind": "prd",
         "title": "Product brief", "statement": "The product in one page.",
         "status": "superseded", "body_chars": 0, "links": {}},
    ]


def data() -> dict:
    payload = sample_config()
    payload["items"] = items()
    payload["bodies"] = {"S1": PAGE_BODY, "DOC1": "# Run\n\nmeasured things.\n",
                         "F1": "# Stripe\n\ncard rail.\n"}
    payload["errors"] = {
        "R999": {"code": "unresolved_ref", "message": 'unresolved ref "R999"',
                 "fix": "run david list"},
        "S1#Nope": {"code": "unresolved_section", "message": "no such section",
                    "fix": "run david show S1 --body"},
    }
    payload["envelopes"]["graph"] = {
        "critical_path": ["F1", "F2"],
        "edges": [{"from": "F1", "to": "F2"}],
        "nodes": [{"ref": "F1", "title": "Stripe", "needs": [], "optional_needs": []},
                  {"ref": "F2", "title": "Mobile pay", "needs": [1], "optional_needs": [1]}],
    }
    payload["envelopes"]["status"] = {
        "schema": 1, "ok": True, "counts": [
            {"kind": "R", "total": 2,
             "states": [{"state": "draft", "count": 1}, {"state": "done", "count": 1}]},
            {"kind": "C", "total": 2,
             "states": [{"state": "not_run", "count": 0}, {"state": "passed", "count": 0},
                        {"state": "failed", "count": 1}, {"state": "waived", "count": 1}]},
            {"kind": "F", "total": 2,
             "states": [{"state": "planned", "count": 1}, {"state": "shipped", "count": 1}]},
        ],
    }
    return payload


@pytest.fixture()
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    root = make_workspace(tmp_path, docs_root="docs")
    (root / "docs").mkdir(exist_ok=True)
    (root / "docs" / "PRD.md").write_text("# Shop PRD\n\nOne page.\n", encoding="utf-8")
    install_fake_david(tmp_path, monkeypatch, config=data())
    monkeypatch.setenv("DAVID_WORKSPACE", str(root))
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS", str(tmp_path / "empty"))
    return root


# ------------------------------------------------------------------------ /info
def test_info_reports_the_david_schema_and_workspace_count(workspace: Path) -> None:
    payload = _client().get("/info").json()
    assert payload["plugin"] == "product"
    assert payload["version"] == _manifest_version()
    assert payload["schema"] == payload["david_schema"] == 1
    assert payload["workspaces"] == 1


# --------------------------------------------------------------------- /projects
def test_projects_are_discovered_workspaces(workspace: Path) -> None:
    row = _client().get("/projects").json()["projects"][0]
    assert row == {"slug": "shop", "name": "Shop", "root": str(workspace), "active": True}


def test_post_projects_refuses_and_writes_nothing(
    workspace: Path, tmp_path: Path
) -> None:
    client = _client()
    response = client.post("/projects", json={"slug": "other", "name": "Other"})
    assert response.status_code == 409
    assert "david init" in response.json()["error"]
    assert response.json()["code"] == "david_init_required"
    logs = tmp_path / "fake-david-calls.jsonl"
    assert not logs.is_file() or all(json.loads(line)["verb"] != "init"
                                     for line in logs.read_text().splitlines())


# ------------------------------------------------------------------------- /prd
def test_prd_returns_the_workspace_document(workspace: Path) -> None:
    payload = _client().get("/project/shop/prd").json()
    assert payload["markdown"] == "# Shop PRD\n\nOne page.\n"


# ---------------------------------------------------------------------- /states
def test_states_follow_david_status_with_failed_criteria_first(workspace: Path) -> None:
    payload = _client().get("/project/shop/states").json()
    assert payload["requirement"] == ["draft", "done"]
    assert payload["criterion"] == ["failed", "not_run", "passed", "waived"]
    assert payload["feature"] == ["planned", "shipped"]
    assert payload["doc"] == ["current", "superseded"]


# --------------------------------------------------------------------- /entries
def test_requirement_entries_are_cards_with_david_links(workspace: Path) -> None:
    payload = _client().get("/project/shop/entries", params={"kind": "requirement"}).json()
    assert [row["ref"] for row in payload["entries"]] == ["R1", "R2"]
    first = payload["entries"][0]
    assert first["title"] == "Pay by card"
    assert first["status"] == "draft"
    assert first["priority"] == "must" and first["phase"] == "mvp"
    assert first["links"] == {"features": 1, "specs": 2, "criteria": 2}
    assert payload["counts"] == {"all": 2, "draft": 1, "done": 1}


def test_summary_is_one_truncated_line(workspace: Path) -> None:
    rows = _client().get("/project/shop/entries", params={"kind": "requirement"}).json()["entries"]
    assert len(rows[0]["summary"]) == 160 and rows[0]["summary"].endswith("\u2026")
    assert "\n" not in rows[0]["summary"]


def test_status_filter_keeps_full_counts(workspace: Path) -> None:
    payload = _client().get("/project/shop/entries",
                            params={"kind": "requirement", "status": "done"}).json()
    assert [row["ref"] for row in payload["entries"]] == ["R2"]
    assert payload["counts"]["all"] == 2


def test_criterion_and_doc_cards(workspace: Path) -> None:
    client = _client()
    criterion = client.get("/project/shop/entries", params={"kind": "criterion"}).json()
    assert [row["ref"] for row in criterion["entries"]] == ["R1.1", "R1.2"]
    assert criterion["entries"][0]["requirement"] == "R1"
    docs = client.get("/project/shop/entries", params={"kind": "doc"}).json()
    rows = {row["ref"]: row for row in docs["entries"]}
    assert rows["DOC1"]["kind"] == "design" and rows["DOC1"]["is_prd"] is False
    assert rows["DOC2"]["kind"] == "prd" and rows["DOC2"]["is_prd"] is True
    assert [row["ref"] for row in docs["entries"]] == ["DOC2", "DOC1"]
    assert all("pinned" not in row for row in docs["entries"])


def test_bad_kind_and_status_are_400(workspace: Path) -> None:
    client = _client()
    assert client.get("/project/shop/entries").status_code == 400
    assert client.get("/project/shop/entries", params={"kind": "nope"}).status_code == 400
    assert client.get("/project/shop/entries",
                      params={"kind": "feature", "status": "done"}).status_code == 400


def test_unknown_workspace_is_404(workspace: Path) -> None:
    response = _client().get("/project/ghost/entries", params={"kind": "requirement"})
    assert response.status_code == 404 and "no david workspace" in response.json()["error"]


# ----------------------------------------------------------------------- /entry
def test_entry_detail_uses_david_fields_and_commands(workspace: Path) -> None:
    payload = _client().get("/project/shop/entry/R1").json()
    assert payload["ref"] == "R1" and payload["kind"] == "requirement"
    assert payload["fields"]["statement"] == LONG_STATEMENT
    assert payload["fields"]["priority"] == "must"
    assert "status_reason" not in payload["fields"]
    assert payload["links"]["criteria"] == ["R1.1", "R1.2"]
    assert payload["links"]["criteria_passed"] == 1
    assert payload["body_chars"] == 0
    assert payload["command"] == "david show R1 --body"
    assert "history" not in payload and "docs" not in payload


def test_entry_unknown_ref_is_404(workspace: Path) -> None:
    response = _client().get("/project/shop/entry/R999")
    assert response.status_code == 404
    assert "unresolved" in response.json()["error"]


# ----------------------------------------------------------------------- /body
def test_body_full_bounded_and_sectioned(workspace: Path) -> None:
    client = _client()
    url = "/project/shop/entry/S1/body"
    full = client.get(url).json()
    assert full["text"] == PAGE_BODY and full["total"] == len(PAGE_BODY)
    assert full["truncated"] is False and full["command"] == "david show S1 --body"
    cut = client.get(url, params={"max_chars": 10}).json()
    assert cut["truncated"] is True and cut["total"] == len(PAGE_BODY)
    assert cut["text"].startswith(PAGE_BODY[:10])
    part = client.get(url, params={"section": "Parity"}).json()
    assert part["text"].startswith("## Parity") and "Limits" not in part["text"]
    assert client.get(url, params={"max_chars": 0}).status_code == 422


def test_body_of_a_criterion_is_refused(workspace: Path) -> None:
    response = _client().get("/project/shop/entry/R1.1/body")
    assert response.status_code == 400 and "has no body" in response.json()["error"]


# ----------------------------------------------------------------------- /graph
def test_graph_nodes_edges_and_critical_path(workspace: Path) -> None:
    payload = _client().get("/project/shop/graph").json()
    nodes = {node["ref"]: node for node in payload["nodes"]}
    assert nodes["F1"] == {"id": 1, "ref": "F1", "title": "Stripe",
                           "status": "planned", "layer": "core"}
    assert payload["edges"] == [{"from": "F1", "to": "F2", "optional": True}]
    assert payload["critical"] == ["F1", "F2"]


# --------------------------------------------------------------------- failures
def test_missing_david_is_a_plain_language_503(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    empty = tmp_path / "no-david-here"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    response = _client().get("/projects")
    assert response.status_code == 503
    assert response.json()["code"] == "david_missing"
    assert "install david" in response.json()["error"]


def test_newer_schema_is_a_loud_500(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = workspace / ".david" / "config.yaml"
    root.write_text(root.read_text().replace("schema_version: 1", "schema_version: 2"))
    response = _client().get("/projects")
    assert response.status_code == 500
    assert response.json()["code"] == "schema_too_new"


def test_david_failure_is_shown_not_swallowed(
    workspace: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = data()
    config["envelopes"]["graph"] = {"schema": 1, "ok": False, "error": {
        "code": "broken_graph", "message": "cycle detected", "fix": "run david check",
    }}
    install_fake_david(tmp_path, monkeypatch, config=config)
    response = _client().get("/project/shop/graph")
    assert response.status_code == 502
    assert response.json()["code"] == "broken_graph"
    assert "cycle detected" in response.json()["error"]


# ------------------------------- HP-54: opening a workspace by explicit path
def _outside_workspace(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, schema: int = 1
) -> Path:
    """A workspace outside every discovery root, with a fake david on PATH."""
    root = tmp_path / "not-on-any-root"
    (root / ".david").mkdir(parents=True)
    (root / ".david" / "config.yaml").write_text(
        f'schema_version: {schema}\nslug: "outside"\nname: "Outside"\n', encoding="utf-8")
    empty = tmp_path / "empty"
    empty.mkdir(exist_ok=True)
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS", str(empty))
    monkeypatch.delenv("DAVID_WORKSPACE", raising=False)
    install_fake_david(tmp_path, monkeypatch, config=data())
    return root


def test_workspaces_route_opens_a_repository_by_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _outside_workspace(tmp_path, monkeypatch)
    client = _client()
    response = client.get("/workspaces", params={"path": str(root)})
    assert response.status_code == 200, response.text
    row = response.json()
    assert row["root"] == str(root) and row["name"] == "Outside" and row["active"] is True
    assert row["slug"].startswith("path-") and "/" not in row["slug"]
    # The token resolves on the existing deck routes with no server-side state.
    entries = client.get("/project/" + row["slug"] + "/entries",
                         params={"kind": "requirement"})
    assert entries.status_code == 200, entries.text
    assert [item["ref"] for item in entries.json()["entries"]] == ["R1", "R2"]


def test_workspaces_route_without_config_is_a_typed_error_naming_david_init(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plain = tmp_path / "plain-repo"
    plain.mkdir()
    response = _client().get("/workspaces", params={"path": str(plain)})
    assert response.status_code == 404
    body = response.json()
    assert body["code"] == "no_workspace"
    assert "david init" in body["error"]
    assert "david init" in body["fix"]
    assert body["fix"].endswith("david init")


def test_workspaces_route_requires_a_path() -> None:
    assert _client().get("/workspaces").status_code == 422


def test_workspaces_route_keeps_the_newer_schema_gate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _outside_workspace(tmp_path, monkeypatch, schema=2)
    response = _client().get("/workspaces", params={"path": str(root)})
    assert response.status_code == 500 and response.json()["code"] == "schema_too_new"


def test_projects_route_reopens_a_remembered_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _outside_workspace(tmp_path, monkeypatch)
    client = _client()
    rows = client.get("/projects", params={"path": str(root)}).json()["projects"]
    assert len(rows) == 1
    assert rows[0]["slug"].startswith("path-") and rows[0]["active"] is True
    assert client.get("/project/" + rows[0]["slug"] + "/states").status_code == 200


def test_a_workspace_that_disappears_is_gone_on_the_next_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _outside_workspace(tmp_path, monkeypatch)
    client = _client()
    first = client.get("/projects", params={"path": str(root)}).json()["projects"]
    assert len(first) == 1
    (root / ".david" / "config.yaml").unlink()
    assert client.get("/projects", params={"path": str(root)}).json()["projects"] == []
    assert client.get("/project/" + first[0]["slug"] + "/states").status_code == 404
