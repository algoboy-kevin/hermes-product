"""Read-only data routes for the desktop page, served entirely from david.

Mounted by the plugin system at ``/api/plugins/product/``. Every fact on the page
comes from a david ``--json`` answer at read time; this module owns no schema, no
body store and no state column, and caches nothing:

  GET  /info                              plugin version, david schema, workspaces
  GET  /projects                          the discovered david workspaces
  GET  /workspaces?path=…                  open one workspace by path (read-only)
  POST /projects                          refused (409): ``david init`` owns that
  GET  /project/{slug}/prd                the workspace's PRD markdown
  GET  /project/{slug}/states             workflow order per kind (from david status)
  GET  /project/{slug}/entries?kind=...   cards by state, with counts
  GET  /project/{slug}/entry/{ref}        one entry: fields, links, body size
  GET  /project/{slug}/entry/{ref}/body   its body, bounded (?section=H&max_chars=N)
  GET  /project/{slug}/graph              features, dependency edges, critical path

The store's pin route and its project-creation write are gone: ``pinned`` is a
store-only field and ``david init`` is the only way a workspace comes into being.
Errors are compact JSON ``{"error": "<message>", "code": "<david code>"}`` —
a missing david, an unknown workspace and a too-new schema are named plainly,
never swallowed as empty data.
"""

from __future__ import annotations

import functools
import importlib.util
import os
import re
import sys
from pathlib import Path
from typing import Any, Callable, Optional

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

_CLIENT_NAME = "hermes_product_david_client"


def _load_client():
    """Load our sibling client without a bare import (other plugins ship modules)."""
    module = sys.modules.get(_CLIENT_NAME)
    if module is not None:
        return module
    path = Path(__file__).resolve().parent.parent / "david_client.py"
    spec = importlib.util.spec_from_file_location(_CLIENT_NAME, path)
    if spec is None or spec.loader is None:               # pragma: no cover
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[_CLIENT_NAME] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(_CLIENT_NAME, None)
        raise
    return module


dc = _load_client()

router = APIRouter()
PLUGIN = "product"


def _plugin_version() -> str:
    """The plugin's version, read from ``plugin.yaml`` — the one file that owns it.

    A literal here meant a version bump could ship a page that reports the last
    release: /info would answer 0.1.0 while the manifest said 1.0.0 and only a
    test noticed. Read it instead; an unreadable manifest reports 0.0.0 rather
    than a plausible lie.
    """
    path = Path(__file__).resolve().parent.parent / "plugin.yaml"
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("version:"):
                return line.split(":", 1)[1].strip().strip("\"'")
    except OSError:                                        # pragma: no cover
        pass
    return "0.0.0"


VERSION = _plugin_version()

#: The page's kind names -> david's index kinds (also accept david's own names).
KIND_CODE = {
    "requirement": "R", "criterion": "C", "feature": "F", "spec": "S", "doc": "DOC",
}
CODE_KIND = {code: kind for kind, code in KIND_CODE.items()}
#: david's list spells the document kind "document", not "doc".
CODE_KIND["document"] = "doc"
KINDS = tuple(KIND_CODE)

#: State order per kind, as david status reports it. The criterion order is fixed:
#: a failure is what you look at first.
CRITERION_ORDER = ("failed", "not_run", "passed", "waived")
WORKFLOW: dict[str, tuple[str, ...]] = {
    "requirement": ("draft", "approved", "in_progress", "done", "dropped"),
    "criterion": CRITERION_ORDER,
    "feature": ("planned", "in_progress", "shipped", "cut"),
    "spec": ("draft", "approved", "implemented", "verified", "superseded"),
    "doc": ("current", "superseded"),
}

#: The field whose text is the card's one-line summary (david's list field names).
SUMMARY_FIELD = {
    "requirement": ("statement", "summary"),
    "criterion": ("statement", "text", "summary"),
    "feature": ("statement", "description", "summary"),
    "spec": ("statement", "summary"),
    "doc": ("statement", "summary"),
}

#: Field order per kind for the detail panel. ``body_chars`` is reported
#: separately; ``links`` and the internal id/kind/ref are not repeated as fields.
FIELD_ORDER: dict[str, tuple[str, ...]] = {
    "requirement": ("title", "statement", "rationale", "priority", "phase", "status",
                    "status_reason", "superseded_by", "blocked", "blocked_reason",
                    "hypothesis_ref", "legacy", "origin", "prd_ref", "notes", "updated_at"),
    "criterion": ("statement", "text", "status", "evidence", "evidence_level",
                  "origin", "notes", "updated_at"),
    "feature": ("title", "statement", "layer", "status", "status_reason", "phase",
                "blocked", "blocked_reason", "origin", "prd_ref", "notes", "updated_at"),
    "spec": ("title", "statement", "status", "status_reason", "superseded_by",
             "origin", "prd_ref", "notes", "updated_at"),
    "doc": ("title", "doc_kind", "statement", "status", "superseded_by",
            "origin", "prd_ref", "notes", "updated_at"),
}

_FLAG_FIELDS = frozenset({"blocked", "legacy", "hypothesis_ref"})
_SUMMARY_MAX = 160
_FLAT_RE = re.compile(r"\s+")
_TRUNC_RE = re.compile(r"… truncated: (\d+) of (\d+) chars\s*$")
_CRITERION_RE = re.compile(r"^R\d+\.\d+$")

#: the page's own cap for one body read; david's ``show --body`` allows 100000
BODY_PAGE_MAX = 100000

client = dc.DavidClient()


# ------------------------------------------------------------------ plumbing
def _error(status: int, message: str, code: str = "", fix: str = "") -> JSONResponse:
    content: dict[str, Any] = {"error": message}
    if code:
        content["code"] = code
    if fix:
        content["fix"] = fix
    return JSONResponse(status_code=status, content=content)


def _guarded(handler: Callable) -> Callable:
    """Turn every david failure into compact JSON with a stable status code."""

    @functools.wraps(handler)
    def wrapper(*args, **kwargs):
        try:
            return handler(*args, **kwargs)
        except dc.DavidMissing as exc:
            return _error(503, str(exc), exc.code, exc.fix)
        except dc.SchemaTooNew as exc:
            return _error(500, str(exc), exc.code, exc.fix)
        except dc.NoWorkspace as exc:
            return _error(404, str(exc), exc.code, exc.fix)
        except dc.RefNotFound as exc:
            return _error(404, str(exc), exc.code, exc.fix)
        except dc.DavidError as exc:
            status = 400 if exc.code == "unresolved_section" else 502
            return _error(status, str(exc), exc.code, exc.fix)
        except ValueError as exc:
            return _error(400, str(exc))

    return wrapper


def _workspace(slug: str) -> Any:
    # An explicitly opened workspace is addressed by a URL-safe token slug. It
    # is re-read on every request — no server-side cache, so a directory that
    # disappeared is a typed 404 on the next read.
    opened = dc.slug_path(slug)
    if opened is not None:
        return dc.read_workspace(opened)
    for workspace in dc.discover_all():
        if workspace.slug == slug:
            return workspace
    raise dc.NoWorkspace(
        f"no david workspace named {slug!r} was found; open a repository with"
        " .david/config.yaml"
    )


def _flat(value: Any) -> str:
    return _FLAT_RE.sub(" ", str(value or "")).strip()


def _summary(value: Any) -> str:
    """One line, at most 160 characters, with an ellipsis when it was cut."""
    text = _flat(value)
    if len(text) <= _SUMMARY_MAX:
        return text
    return text[:_SUMMARY_MAX - 1] + "\u2026"


def _item_kind(item: dict) -> Optional[str]:
    raw = str(item.get("kind") or "")
    return CODE_KIND.get(raw) or (raw if raw in KINDS else None)


def _item_ref(item: dict) -> str:
    return str(item.get("ref") or "")


def _item_number(item: dict) -> int:
    value = item.get("id")
    if isinstance(value, int):
        return value
    match = re.search(r"(\d+)", _item_ref(item))
    return int(match.group(1)) if match else 0


def _items(workspace: Any) -> list[dict]:
    payload = client.list(workspace)
    return [item for item in (payload.get("items") or []) if isinstance(item, dict)]


def _item(workspace: Any, ref: str) -> tuple[str, dict]:
    """The authoritative item for one ref: ``show`` resolves it, ``list`` details it."""
    shown = client.show(workspace, ref)
    if shown.get("ok") is False:
        raise dc.DavidError(str(shown.get("error") or "david show failed"),
                            code="unresolved_ref")
    for item in _items(workspace):
        if _item_ref(item) == ref:
            kind = _item_kind(item)
            if kind is None:
                raise dc.DavidError(f"unsupported item kind {item.get('kind')!r}",
                                    code="unsupported_kind")
            return kind, item
    inner = shown.get("item") or {}
    return str(inner.get("kind") or ""), {"ref": ref, **inner}


def _states(workspace: Any) -> dict[str, list[str]]:
    """State order from david status, falling back to the known v1.0.0 states."""
    try:
        payload = client.status(workspace)
    except dc.DavidError:
        return {kind: list(order) for kind, order in WORKFLOW.items()}
    reported: dict[str, list[str]] = {}
    for row in payload.get("counts") or []:
        kind = CODE_KIND.get(str(row.get("kind") or ""))
        if not kind:
            continue
        states = [str(state.get("state")) for state in (row.get("states") or [])
                  if state.get("state")]
        if kind == "criterion":
            states = [state for state in CRITERION_ORDER if state in states] + [
                state for state in states if state not in CRITERION_ORDER]
        if states:
            reported[kind] = states
    return {kind: reported.get(kind, list(order)) for kind, order in WORKFLOW.items()}


def _link_list(item: dict, key: str) -> list:
    value = (item.get("links") or {}).get(key)
    return value if isinstance(value, list) else []


def _link_counts(kind: str, item: dict) -> dict:
    links = item.get("links") or {}

    def count(key: str) -> int:
        value = links.get(key)
        if isinstance(value, list):
            return len(value)
        return int(value or 0)

    if kind == "requirement":
        return {"features": count("features"), "specs": count("specs"),
                "criteria": count("criteria")}
    if kind == "feature":
        return {"needs": count("needs"), "requirements": count("requirements"),
                "specs": count("specs")}
    if kind == "spec":
        return {"requirements": count("requirements"), "features": count("features")}
    return {}


def _summary_of(kind: str, item: dict) -> str:
    for key in SUMMARY_FIELD[kind]:
        if item.get(key):
            return _summary(item[key])
    return ""


# ------------------------------------------------------------------------ /info
@router.get("/info")
@_guarded
def info() -> dict:
    workspaces = dc.discover_all()
    return {
        "plugin": PLUGIN,
        "version": VERSION,
        "schema": dc.SUPPORTED_SCHEMA,
        "david_schema": dc.SUPPORTED_SCHEMA,
        "workspaces": len(workspaces),
    }


# -------------------------------------------------------------------- /projects
@router.get("/projects")
@_guarded
def projects_list(path: Optional[str] = Query(
    default=None,
    description="UI pointer: a workspace path the user opened earlier",
)) -> dict:
    workspaces = dc.discover_all()
    # The remembered path is a UI preference, not product state. Re-read it on
    # every request so a workspace that vanished stops being offered at once.
    pointer = path.strip() if path and path.strip() else ""
    pointer_workspace: Any = None
    if pointer:
        try:
            pointer_workspace = dc.read_workspace(pointer)
        except dc.SchemaTooNew:
            raise                        # never soften the version gate
        except dc.DavidError:
            pointer_workspace = None     # a broken workspace is not offered
        if pointer_workspace is not None and all(
            other.path != pointer_workspace.path for other in workspaces
        ):
            workspaces = sorted(workspaces + [pointer_workspace],
                                key=lambda workspace: (workspace.slug, str(workspace.path)))
    if workspaces:
        # A workspace on disk is not proof that david can read it: the page's
        # boot request must surface a missing binary instead of an empty deck.
        client.status(workspaces[0])
    explicit = (os.environ.get("DAVID_WORKSPACE") or "").strip()
    active_path = str(Path(explicit).expanduser().resolve()) if explicit else (
        str(Path(pointer).expanduser().resolve()) if pointer else None
    )
    active = next((w for w in workspaces if str(w.path) == active_path), None) or (
        workspaces[0] if workspaces else None)
    rows = []
    for w in workspaces:
        # A path-pointer workspace must keep the token slug that /workspaces
        # issued: discovery may not cover it on the next boot either.
        opened_by_path = (pointer_workspace is not None and w.path == pointer_workspace.path
                          and not (explicit and w.path == Path(explicit).expanduser().resolve()))
        rows.append({
            "slug": dc.workspace_slug(w.path) if opened_by_path else w.slug,
            "name": w.name,
            "root": str(w.path),
            "active": active is not None and w.path == active.path,
        })
    return {"projects": rows}


@router.get("/workspaces")
@_guarded
def workspace_open(path: str = Query(
    ..., min_length=1, description="directory of a repository with .david/config.yaml"
)) -> dict:
    """Open one workspace by path. Read-only: david init owns workspace creation."""
    # A missing .david/ raises NoWorkspace naming the exact `david init` fix;
    # a newer schema stays a loud 500. Nothing is stored on the server.
    workspace = dc.read_workspace(path)
    client.status(workspace)             # a workspace david cannot read is not opened
    return {
        "slug": dc.workspace_slug(workspace.path),
        "name": workspace.name,
        "root": str(workspace.path),
        "active": True,
    }


class NewProject(BaseModel):
    """Kept so the old dialog's POST gets a clear 409 instead of a 404."""

    slug: Optional[str] = None
    name: Optional[str] = None
    root: Optional[str] = None


@router.post("/projects")
def projects_create(spec: NewProject):
    """david init creates workspaces; this plugin never writes one."""
    return _error(409, "Workspaces are created by david init, not by this page."
                       " Run 'david init' in the repository, then reopen the Product page.",
                  "david_init_required")


# ------------------------------------------------------------------------- /prd
@router.get("/project/{slug}/prd")
@_guarded
def project_prd(slug: str):
    workspace = _workspace(slug)
    path = workspace.path / workspace.docs_root / "PRD.md"
    try:
        markdown = path.read_text(encoding="utf-8")
    except OSError:
        markdown = ""
    return {"doc": "PRD", "title": "PRD", "markdown": markdown,
            "hint": "run 'david show PRD --body' or edit docs/PRD.md"}


# ---------------------------------------------------------------------- /states
@router.get("/project/{slug}/states")
@_guarded
def project_states(slug: str) -> dict:
    return _states(_workspace(slug))


# --------------------------------------------------------------------- /entries
@router.get("/project/{slug}/entries")
@_guarded
def project_entries(
    slug: str,
    kind: Optional[str] = Query(default=None, description="requirement|criterion|feature|spec|doc"),
    status: Optional[str] = Query(default=None, description="Only entries in this state"),
):
    if kind is None:
        return _error(400, f"kind is required: {'|'.join(KINDS)}")
    if kind not in KINDS:
        return _error(400, f"unknown kind {kind!r}: expected {'|'.join(KINDS)}")
    workspace = _workspace(slug)
    order = _states(workspace)[kind]
    if status is not None and status not in order:
        return _error(400, f"{status!r} is not a state of {kind} ({'|'.join(order)})")

    rows = [item for item in _items(workspace) if _item_kind(item) == kind]
    counts: dict[str, int] = {"all": len(rows)}
    for state in order:
        counts[state] = 0
    for row in rows:
        state = str(row.get("status") or "unknown")
        counts[state] = counts.get(state, 0) + 1
    rank = {state: index for index, state in enumerate(order)}
    selected = [row for row in rows if status is None or row.get("status") == status]

    def _rank(row: dict) -> tuple:
        # The PRD is a singleton and is not indexed as a DOC; a document whose
        # david `doc_kind` is prd still sorts first, with no store pin flag.
        flags = 0 if row.get("doc_kind") == "prd" else 2
        return (flags, rank.get(str(row.get("status") or ""), len(rank)), str(row.get("ref") or ""))

    selected.sort(key=_rank)
    entries = []
    for row in selected:
        item = {
            "ref": _item_ref(row),
            "id": _item_number(row),
            "title": str(row.get("title") or ""),
            "status": row.get("status"),
            "summary": _summary_of(kind, row),
            "links": _link_counts(kind, row),
        }
        if kind == "requirement":
            item["priority"] = row.get("priority") or None
            item["phase"] = row.get("phase") or None
        elif kind == "feature":
            item["layer"] = row.get("layer") or None
            item["needs"] = [str(v) for v in _link_list(row, "needs")]
        elif kind == "criterion":
            refs = _link_list(row, "requirements")
            match = re.match(r"^(R\d+)", _item_ref(row))
            item["requirement"] = (str(refs[0]) if refs else (match.group(1) if match else None))
        elif kind == "doc":
            item["kind"] = row.get("doc_kind") or "other"
            item["is_prd"] = row.get("doc_kind") == "prd"
        entries.append(item)
    return {"kind": kind, "counts": counts, "entries": entries}


# ----------------------------------------------------------------------- /entry
def _detail_fields(kind: str, item: dict) -> dict:
    """Every non-empty field in S1 order, with flags shown as booleans."""
    fields: dict[str, Any] = {}
    for name in FIELD_ORDER[kind]:
        value = item.get(name)
        if name in _FLAG_FIELDS:
            if isinstance(value, bool):
                fields[name] = value
            elif value not in (None, "", 0, "0", False):
                fields[name] = str(value)
            continue
        if value in (None, ""):
            continue
        fields[name] = value
    return fields


@router.get("/project/{slug}/entry/{ref}")
@_guarded
def project_entry(slug: str, ref: str):
    workspace = _workspace(slug)
    kind, item = _item(workspace, ref)
    body_chars = 0 if kind == "criterion" else int(item.get("body_chars") or 0)
    return {
        "ref": _item_ref(item),
        "kind": kind,
        "fields": _detail_fields(kind, item),
        "links": item.get("links") or {},
        "body_chars": body_chars,
        "command": f"david show {ref} --body",
    }


@router.get("/project/{slug}/entry/{ref}/body")
@_guarded
def project_entry_body(slug: str, ref: str, section: Optional[str] = None,
                       max_chars: int = Query(20000, ge=1, le=BODY_PAGE_MAX)):
    """One entry's body text, bounded by david's own ``--max-chars``."""
    if _CRITERION_RE.match(ref):
        return _error(400, f"{ref} has no body (criteria live in their parent requirement)")
    workspace = _workspace(slug)
    payload = client.show_body(workspace, ref, section=section, max_chars=max_chars)
    text = str(payload.get("body") or "")
    match = _TRUNC_RE.search(text)
    truncated = match is not None
    total = int(match.group(2)) if match else len(text)
    if match:
        text = text[:match.start()].rstrip("\n")
    command = f"david show {ref} --body" + (f" --section {section!r}" if section else "")
    return {"ref": ref, "section": section, "text": text, "total": total,
            "truncated": truncated, "command": command}


# ----------------------------------------------------------------------- /graph
@router.get("/project/{slug}/graph")
@_guarded
def project_graph(slug: str):
    workspace = _workspace(slug)
    payload = client.graph(workspace)
    features = {_item_ref(item): item for item in _items(workspace)
                if _item_kind(item) == "feature"}
    nodes = []
    for node in payload.get("nodes") or []:
        ref = str(node.get("ref") or "")
        item = features.get(ref, {})
        digits = re.search(r"(\d+)", ref)
        nodes.append({
            "id": _item_number(item) or (int(digits.group(1)) if digits else 0),
            "ref": ref,
            "title": str(node.get("title") or item.get("title") or ""),
            "status": item.get("status"),
            "layer": item.get("layer"),
        })
    optional: set[tuple[str, str]] = set()
    for node in payload.get("nodes") or []:
        to_ref = str(node.get("ref") or "")
        for needed in node.get("optional_needs") or []:
            optional.add((f"F{needed}", to_ref))
    edges = []
    for edge in payload.get("edges") or []:
        source, target = str(edge.get("from") or ""), str(edge.get("to") or "")
        edges.append({"from": source, "to": target,
                      "optional": (source, target) in optional})
    return {"nodes": nodes, "edges": edges,
            "critical": [str(ref) for ref in (payload.get("critical_path") or [])]}
