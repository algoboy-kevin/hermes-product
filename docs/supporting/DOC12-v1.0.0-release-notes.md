---
id: DOC12
title: "hermes-product v1.0.0 release notes"
kind: release_notes
summary: "What shipped in v1.0.0: one david-backed desktop page, no store, no tools, no CLI; the corpus state, the measured gates, and the acceptance that is deliberately not claimed."
state: current
links: []
superseded_by: ""
body: ""
---

# hermes-product v1.0.0 release notes

**Version 1.0.0 · cut 2026-11-30 · branch `hp/HP-52-cut` · base `wave/3-implement` @ `c592524`.**

This is the release of the pivot: `david` owns the product model as files in the repository, and
this plugin is one desktop page over `david --json`. It owns no product truth, caches nothing as
truth and writes nothing back. The terminal surface is `david` itself; this plugin ships no agent
tools, no hooks and no CLI verbs. See [the PRD](../PRD.md) for the rulings and
[DOC10](DOC10-architecture.md) for the shape and boundaries.

## Cut {#cut}

- `plugin.yaml` version `0.1.0` → `1.0.0`; description now names the david-backed page and the
  absence of a CLI and tool surface. `provides_tools: []`, `provides_hooks: []`.
- `requires_hermes: ">=0.21.5"` is unchanged. Checked: `hermes --version` reports `Hermes Agent
  v0.21.5+8679.ga50406d (2026.9.24) · upstream a50406d9`, which meets the floor; `hermes plugins
  validate` parses the spec; the registration surface did not move (0 tools, 0 hooks, 0 CLI verbs).
  The floor was raised only if a real requirement moved — none did.
- No requirement, feature, spec or item was added, removed or re-scoped by this cut. No tag and no
  merge were made here; the parent tags after the release PR.

## 1. What shipped {#shipped}

The page described in [DOC2](DOC2-ui-layout.md), fed entirely by `david`:

- **Deck by kind.** Requirements, acceptance criteria, features, specs and documents each get a
  view; cards carry kind badges on the Docs deck and a shared pill (F11, R25).
- **State tabs with counts** on every view, taken from `david status --json` counts, never
  recomputed (R18).
- **Docs kind filter** after the state tabs, `All` selected by default, multi-select otherwise
  (R20).
- **Feature graph.** Cards | Graph toggle on the Features view, with edges and critical path from
  `david graph --json`; the page renders, it does not compute (R18).
- **PRD landing.** The page opens on the rendered PRD, which is served as a bounded body slice from
  `david show` (R17).
- **Workspace discovery and folder open (HP-54).** `.david/config.yaml` workspaces are found by
  default; a read-only folder picker opens one outside the search path. The remembered path is a
  pointer, not product knowledge.
- **Typed david failures.** `david_client.py` (HP-48) is the subprocess seam: non-zero exit or
  `ok:false` surfaces `code`, `message` and `fix` in the page; a newer envelope `schema` or workspace
  `schema_version` is refused loudly, never best-effort parsed. Nothing is cached between reads.

The store is frozen: `~/.hermes/product/product.db` is history, read by no runtime path. Its record
is [DOC11](DOC11-v0.1-store-archive.md).

## 2. What the corpus says {#corpus}

Measured with `david status --json` and `david list --json` on this branch:

| kind | total | states |
|---|---|---|
| requirements | 25 | 4 done (R17, R18, R20, R25), 21 dropped with recorded reasons |
| features | 14 | 1 shipped (F11), 13 cut with recorded reasons |
| specs | 7 | 7 implemented |
| documents | 10 | 9 current, 1 superseded (the PRD is a `david` singleton, not an item) |
| reviews | 1 | 1 approved (REV1) |
| criteria | 44 | 14 waived on REV1, 30 not_run |

The four live requirements are [R17](../requirements/R17-desktop-navigation.yaml) (one page,
workspace switching, PRD landing), [R18](../requirements/R18-card-views-by-state.yaml) (cards by
state, feature graph), [R20](../requirements/R20-docs-deck-kind-filter.yaml) (Docs kind filter) and
[R25](../requirements/R25-document-kind-badge-on-every-document-card.yaml) (kind badge on every
document card). They remain `done` because every criterion is passed or waived.

The 21 retired requirements are R1–R16 and R19, R21, R22, R23, R24. **Their reasons are not
repeated here**: each item file carries a `state_reason`, and the reasons are linked from
[the PRD requirement table](../PRD.md#requirements), from [DOC10 §2](DOC10-architecture.md#2-package-layout-after-the-split)
and [DOC10 §5](DOC10-architecture.md#5-where-the-old-architecture-went). The five later retirements
are [R19](../requirements/R19-document-kinds-for-release-notes-and-run-logs.yaml),
[R21](../requirements/R21-provenance-of-requirements-features-and-specs.yaml),
[R22](../requirements/R22-lint-a-ready-card-that-cites-nothing.yaml),
[R23](../requirements/R23-lint-a-card-completed-without-review.yaml) and
[R24](../requirements/R24-list-a-release-s-scope-by-phase.yaml); the thirteen cut features are
F1–F10 and F12–F14, with the same ruling recorded per item. [REV1](../reviews/REV1-owner-acceptance-desktop-page.md)
is the owner's acceptance and the source of the 14 waived criteria.

## 3. Gates at the cut {#gates}

All commands were run in the release worktree; output is quoted verbatim. `david validate` and
`david check` were re-run after this file was added.

```text
$ david validate
60 files, 0 problems

$ david check
check: 0 errors, 0 warnings
```

`make test` was run twice. Before the version bump, on the base commit `c592524`, the full suite
was green:

```text
$ make test
71 passed, 1 warning in 10.83s
```

After the `plugin.yaml` bump to `1.0.0` on this branch it is red:

```text
$ make test
F......................................................................  [100%]
=================================== FAILURES ===================================
____________ test_info_reports_the_david_schema_and_workspace_count ____________
>       assert payload["version"] == _manifest_version()
E       AssertionError: assert '0.1.0' == '1.0.0'
tests/test_dashboard_david.py:137: AssertionError
=========================== short test summary info ============================
FAILED tests/test_dashboard_david.py::test_info_reports_the_david_schema_and_workspace_count
1 failed, 70 passed, 1 warning in 11.21s
```

The cause is outside this card's write roots: `dashboard/plugin_api.py:65` sets
`VERSION = "0.1.0"` and `dashboard/manifest.json:6` carries `"version": "0.1.0"`, while the test
compares `/info` against `plugin.yaml`. Both files are under `dashboard/**`, which this card may
not touch. The version bump is a one-line change in each, owned by a lane with that write root;
until it lands, CI `pytest` is red for this reason and no other.

The remaining gates are green on this branch:

```text
$ make test-ui
node --test tests/ui/core.test.mjs && node tests/ui/esm-render.mjs
ℹ tests 74
ℹ suites 0
ℹ pass 74
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
checks: 221, failures: 0
PASS

$ make doctor
Plugin Doctor: /Users/kevin/Documents/Github/hermes-product-wt/HP-52
  manifest: product 1.0.0 (standalone)
  OK: runtime discovery, manifest parsing, import, and registration passed
  registrations: 0 tool(s), 0 hook(s)

$ make validate
✓ manifest — plugin.yaml parses
✓ manifest fields — name, version, description present
✓ requires_hermes — spec '>=0.21.5' parses
✓ config schema — not declared
✓ requires_env — all entries UPPER_SNAKE
✓ loadable — entry: __init__.py, desktop/plugin.js
✓ python dependencies — none declared
✓ capability probe — register() ran in isolation
✓ declared tools — matches registrations
✓ declared hooks — matches registrations
✓ declared middleware — matches registrations
✓ built-in tool collisions — no tools to check
✓ security scan — safe
✓ no core override — no runtime rebinds of Hermes core
✓ desktop surface — stays inside the plugin SDK surface
Validation passed.
```

The `make test` warning is a Starlette deprecation (`httpx` with `starlette.testclient`; install
`httpx2`), not a product finding. `make test-ui` also prints Node's `module.register()` deprecation;
both are dependency warnings.

## 4. What is not verified {#not-verified}

- **No real desktop window was driven during this build.** Only the stub renderer in
  `tests/ui/esm-render.mjs` and the core node tests ran; no Hermes desktop app was opened against
  this branch. The 2026-11-25 acceptance in [REV1](../reviews/REV1-owner-acceptance-desktop-page.md)
  predates the david-backed page (HP-48, HP-54). Visual acceptance is the owner's run, not a
  machine result claimed here.
- **Fourteen criteria are `waived`, not machine-passed**: all criteria of R17, R18, R20 and R25,
  accepted by a person on 2026-11-25 and cited in REV1. The other 30 criteria are `not_run`. In
  particular R19.1, R21.1, R22.1, R23.1 and R24.1 are **not** waived — their requirements are
  `dropped` and HP-49 deleted the capabilities they proved, so waiving them would be a false
  record (DOC10 §2).
- **The PRD is a `david` singleton.** It carries `id: DOC9` for schema reasons but is not an
  addressable item: `david show DOC9 --json` returns `ok: false` with error code `unresolved_ref`
  and exit 1. No requirement, card or review can cite it by id.
- **`AGENTS.md` is frozen by the owner (2026-11-30).** It was read only, never edited, and
  `david init` was not run. Its lines 14–16 still say the five tools "are being removed (HP-49)";
  `plugin.yaml` now declares `provides_tools: []` and `cli.py` is deleted. The correction was
  reported to the parent, not applied here.
- **`pytest` is red on this branch** for the out-of-root version hardcode described in §3. The
  release is not a clean green cut until a lane with `dashboard/**` writes the two version lines.
- **No tag and no merge were made by this card**, and no release build or install from a packaged
  artifact was exercised. The parent tags after the release PR.
