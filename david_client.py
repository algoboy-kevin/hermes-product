"""A dependency-free client for david v1.0.0's ``--json`` contract.

The desktop plugin is a viewer over david, not a second backend. This module does
exactly three things: find david workspaces (a directory with ``.david/config.yaml``
and a ``schema_version``), run one david verb as a subprocess with ``--json``, and
validate the envelope that comes back. It imports nothing outside the standard
library, caches nothing between reads, and never writes a product file.

With no environment override, discovery looks one level below the process cwd,
the git root above this plugin, and ``~/Documents/Github``. A workspace the user
opens by explicit path gets a URL-safe token slug so the existing ``/project/…``
routes can resolve it without the server remembering anything.

Envelope quirks are deliberately handled as a contract, not assumed away:
``status``/``show``/``next``/``trace``/``check`` carry ``schema`` and ``ok``;
``list`` and ``graph`` may omit both. A present ``schema`` above
``SUPPORTED_SCHEMA`` is refused loudly (``SchemaTooNew``) rather than parsed
best-effort. A present ``ok:false``, or any non-zero exit, is a ``DavidError``
carrying david's own ``code``, ``message`` and ``fix`` so the page can show it.
"""

from __future__ import annotations

import base64
import json
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional, Sequence

SUPPORTED_SCHEMA = 1

_CONFIG = ".david/config.yaml"
_SCHEMA_RE = re.compile(r"^\s*schema_version:\s*[\"']?(\d+)[\"']?\s*(?:#.*)?$", re.M)


#: codes that mean "the thing you named does not exist" (a 404 on the page)
_NOT_FOUND_CODES = frozenset({
    "unresolved_ref", "unknown_workspace", "no_such_project", "unresolved_item",
})


# ------------------------------------------------------------------ errors
class DavidError(Exception):
    """Any failure reported by david, with its own code/message/fix preserved."""

    code = "david_error"

    def __init__(
        self,
        message: str,
        *,
        code: Optional[str] = None,
        fix: str = "",
        verb: str = "",
        exit_code: Optional[int] = None,
        payload: Optional[dict] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if code:
            self.code = code
        self.fix = fix
        self.verb = verb
        self.exit_code = exit_code
        self.payload = payload or {}

    def __str__(self) -> str:
        return self.message + (f"  fix: {self.fix}" if self.fix else "")


class DavidMissing(DavidError):
    """The ``david`` executable is not on PATH."""

    code = "david_missing"

    def __init__(self, executable: str = "david") -> None:
        super().__init__(
            f"{executable} is not installed on this machine. The Product page reads"
            " product data from david; install david v1.0 and reopen the page.",
            verb="",
        )
        self.executable = executable


class NoWorkspace(DavidError):
    """No directory with a valid ``.david/config.yaml`` was found."""

    code = "no_workspace"


class SchemaTooNew(DavidError):
    """david answered with a schema this client refuses to guess at."""

    code = "schema_too_new"

    def __init__(self, found: Any, supported: int = SUPPORTED_SCHEMA, verb: str = "") -> None:
        super().__init__(
            f"david answered with schema {found!r}; this plugin understands schema"
            f" {supported}. Update the plugin before reading this workspace.",
            code=self.code, verb=verb,
        )
        self.found = found
        self.supported = supported


class RefNotFound(DavidError):
    """A ref or section does not resolve in this workspace."""

    code = "unresolved_ref"


# --------------------------------------------------------------- workspaces
@dataclass(frozen=True)
class Workspace:
    """One discovered david workspace: the directory that holds ``.david``."""

    path: Path
    slug: str
    name: str
    schema: int
    docs_root: str = "docs"

    @property
    def root(self) -> Path:
        return self.path


def _scalar(text: str, key: str, default: str = "") -> str:
    pattern = re.compile(
        r"^\s*" + re.escape(key) + r":\s*[\"']?(.*?)[\"']?\s*(?:#.*)?$", re.M
    )
    match = pattern.search(text)
    return match.group(1).strip() if match else default


def read_workspace(path: Path | str) -> Workspace:
    """Read one workspace's config. No config / no schema_version -> NoWorkspace.

    The YAML parser is intentionally tiny: the config david writes is flat
    ``key: value`` lines and this module must stay dependency-free.
    """
    root = Path(path).expanduser().resolve()
    config = root / _CONFIG
    if not config.is_file():
        raise NoWorkspace(
            f"no .david/config.yaml found at {root}."
            " Run david init in this repository, then reopen the Product page.",
            fix=f"cd {root} && david init",
        )
    try:
        text = config.read_text(encoding="utf-8")
    except OSError as exc:
        raise NoWorkspace(f"cannot read {config}: {exc}") from exc
    match = _SCHEMA_RE.search(text)
    if match is None:
        raise NoWorkspace(f"{config} has no schema_version")
    schema = int(match.group(1))
    if schema > SUPPORTED_SCHEMA:
        raise SchemaTooNew(schema)
    return Workspace(
        path=root,
        slug=_scalar(text, "slug", root.name),
        name=_scalar(text, "name", root.name),
        schema=schema,
        docs_root=_scalar(text, "docs_root", "docs") or "docs",
    )


def _is_workspace(path: Path) -> bool:
    return (path / _CONFIG).is_file()


def discover(start: Optional[Path | str] = None) -> Workspace:
    """Walk up from ``start`` (default cwd) to the nearest david workspace."""
    here = Path(start or os.getcwd()).expanduser().resolve()
    if not here.is_dir():
        here = here.parent
    for candidate in (here, *here.parents):
        if _is_workspace(candidate):
            return read_workspace(candidate)
    raise NoWorkspace(
        f"no david workspace found at or above {here};"
        " open a repository with .david/config.yaml or run david init"
    )


def _git_root(start: Path) -> Optional[Path]:
    """The git worktree containing ``start``, or None when git says there is none."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(start), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=5, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    text = proc.stdout.strip()
    return Path(text) if text else None


def default_roots() -> list[Path]:
    """Where to look with no environment override, in priority order.

    The plugin's process cwd is rarely where a person keeps repositories, so we
    also try the git worktree above this plugin and the conventional GitHub
    folder. An absent folder is skipped silently. Recomputed on every discovery.
    """
    roots = [Path.cwd()]
    git_root = _git_root(Path(__file__).resolve().parent)
    if git_root is not None:
        roots.append(git_root)
    github = Path.home() / "Documents" / "Github"
    if github.is_dir():
        roots.append(github)
    unique: list[Path] = []
    seen: set[Path] = set()
    for root in roots:
        key = root.resolve()
        if key not in seen:
            seen.add(key)
            unique.append(root)
    return unique


def workspace_slug(path: Path | str) -> str:
    """A URL-safe slug for a workspace opened by explicit path.

    The page keeps the path as a UI preference (a pointer); this token lets the
    existing ``/project/{slug}/…`` routes resolve it with no server-side state.
    """
    raw = str(Path(path).expanduser().resolve()).encode("utf-8")
    return "path-" + base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def slug_path(slug: str) -> Optional[Path]:
    """Reverse :func:`workspace_slug`; None for an ordinary config slug."""
    if not slug.startswith("path-"):
        return None
    token = slug[len("path-"):]
    if len(token) < 8:                   # a real token encodes an absolute path
        return None
    try:
        raw = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4))
        text = raw.decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return None
    path = Path(text)
    return path if path.is_absolute() else None


def discover_all(roots: Optional[Sequence[Path | str]] = None) -> list[Workspace]:
    """List workspaces the page can open, one level below each search root.

    Sources, in order: ``DAVID_WORKSPACE`` (an explicit workspace),
    ``HERMES_PRODUCT_WORKSPACE_ROOTS`` (os.pathsep-separated roots), then
    :func:`default_roots` (cwd, the plugin's git root, ``~/Documents/Github``).
    Symlinked children are never followed and an unreadable root is skipped, not
    raised. A broken workspace is not offered; a newer ``schema_version`` is
    still refused loudly. Nothing is cached: a removed workspace disappears on
    the next call.
    """
    explicit = os.environ.get("DAVID_WORKSPACE", "").strip()
    if roots is None:
        raw = os.environ.get("HERMES_PRODUCT_WORKSPACE_ROOTS", "")
        configured = [part for part in raw.split(os.pathsep) if part.strip()]
        roots = configured or default_roots()
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    for root in roots:
        base = Path(root).expanduser().resolve()
        if not base.is_dir():
            continue
        candidates.append(base)
        try:
            children = sorted(
                (child for child in base.iterdir() if child.is_dir() and not child.is_symlink()),
                key=lambda child: child.name,
            )
        except OSError:
            children = []                 # an unreadable root is skipped, not raised
        candidates.extend(children)
    found: dict[Path, Workspace] = {}
    for candidate in candidates:
        if not _is_workspace(candidate):
            continue
        try:
            workspace = read_workspace(candidate)
        except SchemaTooNew:
            raise                        # a newer schema is never parsed best-effort
        except DavidError:
            continue                     # a broken workspace is not offered to the page
        found[workspace.path] = workspace
    return sorted(found.values(), key=lambda workspace: (workspace.slug, str(workspace.path)))


# ------------------------------------------------------------------- client
class DavidClient:
    """Run david verbs against one workspace, returning validated envelopes."""

    def __init__(self, executable: str = "david", timeout: float = 20.0) -> None:
        self.executable = executable
        self.timeout = timeout

    def run(self, workspace: Workspace | Path | str, verb: str,
            *args: str) -> dict[str, Any]:
        root = workspace.path if isinstance(workspace, Workspace) else Path(workspace)
        command = [self.executable, verb, *args, "--json"]
        try:
            proc = subprocess.run(
                command, cwd=str(root), capture_output=True, text=True,
                timeout=self.timeout, check=False,
            )
        except FileNotFoundError as exc:
            raise DavidMissing(self.executable) from exc
        except subprocess.TimeoutExpired as exc:
            raise DavidError(
                f"david {verb} timed out after {self.timeout:g}s", code="timeout", verb=verb,
            ) from exc

        payload = _parse(proc.stdout, verb=verb)
        if proc.returncode != 0:
            code, message, fix = _failure(payload, proc.stderr)
            error = RefNotFound if code in _NOT_FOUND_CODES else DavidError
            raise error(
                message or f"david {verb} exited {proc.returncode}",
                code=code, fix=fix, verb=verb, exit_code=proc.returncode, payload=payload,
            )
        return _validate(payload, verb=verb)

    # -- the verbs the page uses -----------------------------------------
    def status(self, workspace: Workspace) -> dict[str, Any]:
        return self.run(workspace, "status")

    def list(self, workspace: Workspace, *, phase: Optional[str] = None,
             state: Optional[str] = None) -> dict[str, Any]:
        args: list[str] = []
        if phase:
            args += ["--phase", phase]
        if state:
            args += ["--state", state]
        return self.run(workspace, "list", *args)

    def show(self, workspace: Workspace, ref: str) -> dict[str, Any]:
        return self.run(workspace, "show", ref)

    def show_body(self, workspace: Workspace, ref: str, *, section: Optional[str] = None,
                  max_chars: Optional[int] = None) -> dict[str, Any]:
        args = [ref, "--body"]
        if section:
            args += ["--section", section]
        if max_chars is not None:
            args += ["--max-chars", str(max_chars)]
        return self.run(workspace, "show", *args)

    def graph(self, workspace: Workspace) -> dict[str, Any]:
        return self.run(workspace, "graph")

    def check(self, workspace: Workspace) -> dict[str, Any]:
        return self.run(workspace, "check")

    def next(self, workspace: Workspace) -> dict[str, Any]:
        return self.run(workspace, "next")

    def trace(self, workspace: Workspace, ref: str) -> dict[str, Any]:
        return self.run(workspace, "trace", ref)


# --------------------------------------------------------------- envelopes
def _parse(stdout: str, *, verb: str) -> dict[str, Any]:
    text = (stdout or "").strip()
    if not text:
        return {}
    try:
        payload = json.loads(text)
    except (TypeError, ValueError) as exc:
        raise DavidError(
            f"david {verb} did not answer with JSON: {text[:160]!r}",
            code="bad_json", verb=verb,
        ) from exc
    if not isinstance(payload, dict):
        raise DavidError(
            f"david {verb} answered with {type(payload).__name__}, expected a JSON object",
            code="bad_json", verb=verb,
        )
    return payload


def _validate(payload: dict[str, Any], *, verb: str) -> dict[str, Any]:
    schema = payload.get("schema")
    if schema is not None:
        if isinstance(schema, bool) or not isinstance(schema, int):
            raise DavidError(
                f"david {verb} answered with a non-numeric schema {schema!r}",
                code="bad_schema", verb=verb, payload=payload,
            )
        if schema > SUPPORTED_SCHEMA:
            raise SchemaTooNew(schema, verb=verb)
        if schema < 1:
            raise DavidError(
                f"david {verb} answered with unsupported schema {schema!r}",
                code="bad_schema", verb=verb, payload=payload,
            )
    if payload.get("ok") is False:
        code, message, fix = _failure(payload, "")
        error = RefNotFound if code in _NOT_FOUND_CODES else DavidError
        raise error(message or f"david {verb} failed", code=code, fix=fix,
                    verb=verb, payload=payload)
    return payload


def _failure(payload: dict[str, Any], stderr: str) -> tuple[str, str, str]:
    error = payload.get("error")
    if isinstance(error, dict):
        return (
            str(error.get("code") or "david_error"),
            str(error.get("message") or ""),
            str(error.get("fix") or ""),
        )
    if isinstance(error, str):
        return "david_error", error, ""
    text = (stderr or "").strip()
    if not text:
        return "david_error", "", ""
    # plain david errors look like: "error  code  message  fix: ..."
    match = re.search(r"error\s+(\S+)\s+(.*?)\s+fix:\s*(.*)$", text, re.S)
    if match:
        return match.group(1), match.group(2).strip(), match.group(3).strip()
    return "david_error", text.replace("\n", " ")[:300], ""
