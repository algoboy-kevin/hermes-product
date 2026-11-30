"""The desktop page's render fixtures come from the REAL david-backed API.

The API used to be generated from a throwaway SQLite store; now it is generated
from a fake david workspace on PATH, so the shapes the page tests are pinned to
the same route shapes the plugin actually serves. Regenerate with:

    UPDATE_UI_FIXTURES=1 pytest tests/test_ui_fixtures.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from test_david_client import install_fake_david, make_workspace, sample_config  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "ui" / "fixtures" / "api-entries.json"
API_FILE = ROOT / "dashboard" / "plugin_api.py"

SPEC_BODY = ("# Payments contract\n\nCharge a card with a PaymentIntent and 3DS.\n\n"
             "## Webhooks\n\nVerify the signature, then record the event once.\n\n"
             "## Limits\n\nNo retries after a hard decline.\n")


def _client() -> TestClient:
    spec = importlib.util.spec_from_file_location("product_plugin_api_fixture_gen", API_FILE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    app = FastAPI()
    app.include_router(module.router)
    return TestClient(app)


def _build(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> dict:
    root = make_workspace(tmp_path, slug="shop", name="Shop")
    docs = [
        {"ref": "DOC1", "id": 1, "kind": "document", "doc_kind": "report",
         "title": "Run report", "statement": "What the first run measured.",
         "status": "current", "body_chars": 21},
        {"ref": "DOC2", "id": 2, "kind": "document", "doc_kind": "release_notes",
         "title": "v0.1 release notes", "statement": "Frozen notes for the v0.1 cut.",
         "status": "current", "body_chars": 16},
        {"ref": "DOC3", "id": 3, "kind": "document", "doc_kind": "run_log",
         "title": "Tape load run", "statement": "What the 2026-11-25 tape-load run did.",
         "status": "current", "body_chars": 17},
    ]
    items = [
        {"ref": "R1", "id": 1, "kind": "requirement", "title": "Pay by card",
         "statement": "A buyer can pay by card at checkout", "priority": "must",
         "phase": "mvp", "status": "done", "body_chars": 42,
         "links": {"features": ["F1"], "specs": ["S1"], "criteria": ["R1.1", "R1.2"],
                   "criteria_passed": 1, "criteria_total": 2}},
        {"ref": "R1.1", "id": 1, "kind": "criterion",
         "statement": "Given a card, then it is charged", "status": "passed",
         "evidence": "test_charge", "links": {"requirements": ["R1"]}},
        {"ref": "F1", "id": 1, "kind": "feature", "title": "Stripe", "layer": "core",
         "statement": "Card payments through Stripe", "status": "shipped",
         "body_chars": 0, "links": {"needs": [], "requirements": ["R1"], "specs": ["S1"]}},
        {"ref": "S1", "id": 1, "kind": "spec", "title": "Payments",
         "statement": "How a card is charged.", "status": "implemented",
         "body_chars": len(SPEC_BODY),
         "links": {"requirements": ["R1"], "features": ["F1"]}},
        {"ref": "S2", "id": 2, "kind": "spec", "title": "Saved cards",
         "statement": "How cards are saved.", "status": "draft", "body_chars": 0,
         "links": {"requirements": [], "features": []}},
    ] + docs
    config = sample_config()
    config["items"] = items
    config["bodies"] = {"S1": SPEC_BODY, "DOC1": "# Run 1\n\nCharged 31 cards.\n"}
    install_fake_david(tmp_path, monkeypatch, config=config)
    monkeypatch.setenv("DAVID_WORKSPACE", str(root))
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS", str(tmp_path / "empty"))

    client = _client()
    out: dict = {"entries": {}, "bodies": {}, "lists": {}}
    for ref in ("R1", "R1.1", "F1", "S1", "S2", "DOC1", "DOC2", "DOC3"):
        response = client.get(f"/project/shop/entry/{ref}")
        assert response.status_code == 200, (ref, response.text)
        out["entries"][ref] = response.json()
    for name, url in (("S1", "/project/shop/entry/S1/body"),
                      ("S1#Webhooks", "/project/shop/entry/S1/body?section=Webhooks"),
                      ("S1#cut", "/project/shop/entry/S1/body?max_chars=60"),
                      ("DOC1", "/project/shop/entry/DOC1/body")):
        response = client.get(url)
        assert response.status_code == 200, (name, response.text)
        out["bodies"][name] = response.json()
    response = client.get("/project/shop/entries?kind=doc")
    assert response.status_code == 200, response.text
    out["lists"]["doc"] = response.json()
    return out


def test_ui_fixture_matches_what_the_api_returns(monkeypatch, tmp_path: Path) -> None:
    generated = _build(monkeypatch, tmp_path)
    text = json.dumps(generated, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if os.environ.get("UPDATE_UI_FIXTURES") == "1":
        FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        FIXTURE.write_text(text, encoding="utf-8")
    assert FIXTURE.is_file(), "run with UPDATE_UI_FIXTURES=1 to create the fixture"
    assert FIXTURE.read_text(encoding="utf-8") == text, (
        "tests/ui/fixtures/api-entries.json is out of date with the API;"
        " regenerate with UPDATE_UI_FIXTURES=1")


def test_the_fixture_has_the_shapes_that_once_crashed_the_page(monkeypatch, tmp_path: Path) -> None:
    generated = _build(monkeypatch, tmp_path)
    requirement = generated["entries"]["R1"]
    # david's list carries the two counters beside the id lists; they are numbers,
    # not arrays, and must never reach values.map on the page.
    assert requirement["links"]["criteria_total"] == 2
    assert requirement["links"]["criteria_passed"] == 1
    assert isinstance(requirement["links"]["features"], list)
    assert requirement["body_chars"] == 42 and generated["entries"]["S2"]["body_chars"] == 0
    assert generated["bodies"]["S1#cut"]["truncated"] is True
    # Every doc row of the list route carries its david `doc_kind`, which is what
    # the Docs kind filter reads client-side (HP-29).
    docs = generated["lists"]["doc"]["entries"]
    assert all("kind" in row for row in docs)
    assert {row["kind"] for row in docs} == {"report", "release_notes", "run_log"}
    assert all("history" not in row and "docs" not in row for row in generated["entries"].values())
