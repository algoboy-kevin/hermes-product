"""HP-14a contract, re-pointed: the route shapes the page consumes survive the move
from the frozen store to david.

The old tests in this file seeded a SQLite store; there is no store in the runtime
any more. These tests keep the route-shape and read-only guarantees they stood for,
using a fake david workspace on PATH instead.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from test_david_client import install_fake_david, make_workspace, sample_config  # noqa: E402

API_FILE = Path(__file__).resolve().parent.parent / "dashboard" / "plugin_api.py"
FILES_NOW_READ_FROM_DAVID = (API_FILE, API_FILE.parent.parent / "david_client.py")


def _client() -> TestClient:
    spec = importlib.util.spec_from_file_location("product_plugin_api_under_test", API_FILE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    app = FastAPI()
    app.include_router(module.router)
    return TestClient(app)


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    root = make_workspace(tmp_path)
    (root / "docs").mkdir(exist_ok=True)
    (root / "docs" / "PRD.md").write_text("# PRD\n\nThe plan.\n", encoding="utf-8")
    config = sample_config()
    config["items"] = [
        {"ref": "R1", "id": 1, "kind": "requirement", "title": "Pay by card",
         "statement": "A buyer can pay by card", "status": "draft", "body_chars": 0,
         "links": {"features": [], "specs": [], "criteria": []}},
        {"ref": "F1", "id": 1, "kind": "feature", "title": "Stripe", "layer": "core",
         "status": "planned", "body_chars": 0, "links": {"needs": []}},
    ]
    config["bodies"] = {"R1": "# R1\n\nSome context.\n"}
    install_fake_david(tmp_path, monkeypatch, config=config)
    monkeypatch.setenv("DAVID_WORKSPACE", str(root))
    monkeypatch.setenv("HERMES_PRODUCT_WORKSPACE_ROOTS", str(tmp_path / "empty"))
    return _client()


def test_no_sqlite_or_store_is_left_in_the_runtime_modules() -> None:
    for path in FILES_NOW_READ_FROM_DAVID:
        source = path.read_text()
        assert "sqlite3" not in source and "product.db" not in source
        assert "import store" not in source and "from store" not in source


def test_all_the_page_routes_still_answer(client: TestClient) -> None:
    urls = [
        "/info", "/projects", "/project/shop/prd", "/project/shop/states",
        "/project/shop/entries?kind=requirement", "/project/shop/entry/R1",
        "/project/shop/entry/R1/body", "/project/shop/graph",
    ]
    for url in urls:
        response = client.get(url)
        assert response.status_code == 200, (url, response.text)


def test_no_route_writes(client: TestClient) -> None:
    assert client.post("/projects", json={"slug": "shop", "name": "Shop"}).status_code == 409
    assert client.post("/project/shop/entry/R1/pin").status_code in (404, 405)


def test_entries_keep_the_count_and_card_shape(client: TestClient) -> None:
    payload = client.get("/project/shop/entries", params={"kind": "requirement"}).json()
    assert payload["kind"] == "requirement"
    assert payload["counts"]["all"] == 1 and payload["counts"]["draft"] == 1
    card = payload["entries"][0]
    assert set(card) >= {"ref", "id", "title", "status", "summary", "links"}


def test_detail_never_includes_body_text_until_asked(client: TestClient) -> None:
    detail = client.get("/project/shop/entry/R1")
    assert "Some context." not in detail.text
    body = client.get("/project/shop/entry/R1/body").json()
    assert body["text"] == "# R1\n\nSome context.\n"
