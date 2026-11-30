---
id: DOC10
title: "hermes-product architecture (v1.0.0)"
kind: design
summary: "v1.0.0 architecture: the item files in git are the product truth, david v1.0.0 reads and gates them, and this plugin renders david's --json answers in the desktop page while holding no product state between reads."
state: current
links: []
superseded_by: ""
body: ""
---

# hermes-product architecture (v1.0.0)

This document describes the product told in [the PRD](../PRD.md). It is the plugin's record of
*shape and boundaries*: where a fact lives, which process reads it, what happens when a read
cannot be trusted. It does not define item schemas, state machines, evidence rules or any other
rule david owns; those are linked, never restated, in section 6.

## 1. Process and data flow, end to end

**Question: what happens between an item file in git and a card on the page?**

The files are the truth. A worker edits a requirement's YAML or a document's Markdown, commits
it, and david reads the working tree at the next request. The plugin is downstream of every
read: it calls david with `--json`, renders the answer, and forgets it.

```text
  docs/requirements/R*.yaml ─┐
  docs/features/F*.md ───────┤
  docs/specs/S*.md ──────────┼──▶ david validate            (per-file schema)
  docs/supporting/DOC*.md ───┼──▶ david check               (refs, ids, cycles, gates, evidence)
  docs/PRD.md ───────────────┼──▶ david status               (counts, progress, problems, next)
  .david/config.yaml ────────┼──▶ david list [--phase V]     (one line per item, or --json)
  .david/schema/*.json ──────┼──▶ david show [REF] [--body]  (detail; --section --max-chars bound the text)
  .git (HEAD, or --rev REV) ─┴──▶ david trace [REF]          (connected tree, evidence locations)
                                  david next [--phase V]     (one action, why, read[], steps)
                                             │
                                   one --json envelope per call (section 3)
                                             │
                                             ▼
                                  david_client.py  (subprocess seam, HP-48)
                                             │
                                             ▼
                            dashboard/plugin_api.py GET routes
                                             │
                                             ▼
                   desktop/plugin.js deck: views, state tabs, kind badges,
                   Cards | Graph toggle, detail panel
                            │
                            └── the page shows the command; it does not execute it:
                                  david new       scaffolds an item file
                                  david set       writes one state line, after the gate
                                  david sync --cards  prints proposals, writes nothing
```

Every arrow above names a verb present in `david --help` or a file in this repository; the flags
shown are the ones in `david show --help`, `david list --help`, `david next --help` and
`david check --help`. Nothing in the diagram invents a plugin-side query: the page cannot ask a
question david has no verb for.

The rule this encodes: **the plugin holds no product state between reads.** It keeps no row, no
status column, no body copy, no derived graph and no cache held as truth. The only thing it may
remember is a workspace path so the page can reopen the same repository (the `STORAGE_KEY` in
`desktop/plugin.js`); that is a pointer, not product knowledge. Restarting the plugin or closing
the page therefore loses nothing — the next read re-derives everything from the same files.
A write happens only when a person or an agent runs `david set` or edits a file; the page shows
the command rather than running it, as [the PRD](../PRD.md) §3 rules.

## 2. Package layout after the split

**Question: which modules survive, and which are deleted rather than ported?**

The split follows one test: a module that *computes or stores a product fact* belongs to david;
a module that *displays or transports an answer* stays here. The surviving modules are real
files in this repository today, repointed from the store to david's JSON.

| Surviving file | Role in v1.0.0 | What changes |
|---|---|---|
| `desktop/plugin.js` | Page shell **and deck layout**: workspace header, focus views, state tabs with counts, card kind badges, Cards \| Graph toggle, detail panel. | Fetches the same deck shape from read-only routes; still shows commands instead of edit forms. Layout behaviour stays as recorded in [DOC2](DOC2-ui-layout.md). |
| `dashboard/plugin_api.py` | Read-only GET routes that hand the page its cards, detail, bounded body and graph. | Replaces its `mode=ro` store reads with calls to the david client; `POST /projects` and the pin write route go away — the page initialises nothing ([PRD](../PRD.md) §5). |
| `david_client.py` (new, HP-48) | The **subprocess seam**: discovery of `.david/config.yaml`, one `run(verb, *args)` that builds `david <verb> --json` argv, captures stdout/stderr and returns the parsed envelope, and the version gate of section 3. | Written this wave; it is the only place the plugin touches david's process. |

`kanban_reader.py` is **not** on this list. HP-49 deleted the whole module — its SQLite board reader,
its write helpers and the three pure mapping helpers. After `external.py` and `lint.py` went there
was no importer of the mapping left; `david sync --cards` reads cards, and `david show` / `david trace`
render the links. Nothing in the page depends on those helpers.

Nothing is ported from the deleted half. Each deletion names the david verb or file that
replaces it:

| Deleted from this repo | Replaced by |
|---|---|
| `store.py` — the SQLite schema, `SCHEMA_V1`, `MIGRATIONS`, id counters, link tables, history table | The git-tracked item files under `docs/` and `.david/config.yaml`; `david init` creates a workspace, `david show` / `david list` read it. |
| `migrate_fg.py` and the one-time store converters | The migrated item files themselves; the frozen v0.x export is an archive, read by nothing (section 4, section 5). |
| `model.py` — the plugin's entity schema and validation | `.david/schema/*.schema.json` and `david validate`; `david --help` names the verbs. |
| `cli.py` — the `hermes product` verb tree, including `lint`, `apply` and `sync --apply` | `david --help` verbs: `david check` (aliases `lint`, `verify`), `david set`, `david sync`, `david list`, `david show`. The plugin ships no CLI. |
| `agent_tools.py` and `plugin.yaml`'s `provides_tools` (`product_show`, `product_trace`, `product_next`, `product_list`, `product_lint`) | Removed by owner ruling (2026-11-30): this plugin is a surface for a person, not an LLM tool surface. An agent reads the same facts with `david status/list/show/trace/next/check`; nothing is lost but a second, thinner copy of them. |
| `apply_plan.py`, `dryrun.py` and the write-planning parts of `plan.py` | `david new` (scaffold), `david set` (the only gated state writer), and file edits. There is no batch writer and no throwaway store to rehearse against. |
| `external.py` and `kanban_reader.py`'s board reader | `david sync --cards` prints proposals and writes nothing; `david show` / `david trace` render the links. |
| `lint.py`, `scan.py`, `verify.py` | `david check` reports references, ids, cycles, gates and findings; `david check --rev` resolves evidence at a revision. |
| `docs_text.py` and `--body` / `--body-file` / `doc read` body storage | The Markdown after an item's front matter; `david show --body --section --max-chars` returns a bounded slice. |
| `export.py`, `importmd.py`, `adopt.py`, `fold.py` | Git is the copy and the history. `fold.py` and `adopt.py` were one-time bridges into the store; the store is gone. |
| `graph.py`, `code_coverage.py` | `david graph --json` (with `--critical`) and `david check` findings; the page renders the answer. |

### Evidence retired with the store (HP-49)

Five criteria of live desktop requirements had their only proof in store-era test files that HP-49
deleted. Those proofs are waived on the HP-49 owner ruling (commit `8fe63ef`), not re-proved; the
requirements stay `done` as the record of what v0.1 delivered. The lost proof and its disposition
are named here so a reviewer can find them:

- R19.1 - waived on the HP-49 ruling: tests/test_doc_kinds.py was deleted with the store CLI; the kinds remain in the page DOC_KINDS enum (tests/ui/core.test.mjs).
- R21.1 - waived on the HP-49 ruling: tests/test_origin.py was deleted; provenance now lives in item bodies, not as a field or a list filter.
- R22.1 - waived on the HP-49 ruling: tests/test_lint_cards.py was deleted; card lint is no longer a plugin verb, and david sync --cards only prints proposals.
- R23.1 - waived on the HP-49 ruling: tests/test_lint_cards.py was deleted; review gates belong to david check.
- R24.1 - waived on the HP-49 ruling: tests/test_phase_filter.py was deleted; the phase filter survives as david list --phase (tests/test_david_client.py).

## 3. The contract with david

**Question: what exactly crosses the process boundary?**

`--json` is the whole interface. The envelope fields below were read from `david status --json`
in this workspace, not assumed; `david show --json`, `trace --json`, `next --json`,
`check --json`, `validate --json`, `doctor --json` and `list --json` were checked too.

| Field | Where it was observed | What the plugin does with it |
|---|---|---|
| `schema` | `status`, `show`, `trace`, `next`, `check`, `validate`, `doctor` (value `1`) | The version gate: if it is newer than the plugin supports, refuse the response. |
| `command` | every verb checked, including `list` and `graph` | Assert it matches the verb invoked; a mismatch is a refusal, not a different view. |
| `ok` | `status`, `show`, `trace`, `next`, `check`, `validate`, `doctor` | `false` means show `error` verbatim and render no card from that response. |
| counts | `status.counts[]` (per kind and state), `progress`, `status.problems.{validate,check_errors,check_warnings,unknown}`, `validate.files`/`problems`, `check.errors`/`warnings`, `next.count`, `list.count`, `graph.nodes`/`edges` | Build the state tabs, the tallies and the graph; copied, never recomputed. |
| `problems` | `validate.problems` (per file), `status.problems`, `doctor.unmanaged`/`duplicates` | A gate result, not a body: display it and stop rather than guessing which items are sound. |
| `actions[]` | `next` | Each action's `action`, `item`, `why`, `read[]`, `steps`, `requires_approval` and `blocked[]` is the shape the page shows; it never picks its own work. |
| findings | `check.findings[]`: `code`, `severity`, `ref`, `file`, `field`, `message`, `fix` | Render the ref, message and fix; sorting and severity stay david's. |

A refusal has a shape too: `david show R999 --json` returned `ok: false` with
`error: {code: "unresolved_ref", message: ..., fix: "run david list to see valid ids"}` and exit 1.
The client passes `code`, `message` and `fix` through.

The minimum workspace `schema_version` is the one in [`.david/config.yaml`](../../.david/config.yaml):
`schema_version: 1`; `david doctor --json` reports the same value. Two rules follow and are
non-negotiable:

1. A workspace whose `schema_version` is newer than **1** is refused loudly — name the config
   file, its version and the supported version, and open nothing.
2. An envelope whose `schema` is newer than **1** is refused loudly — name the verb and the
   version, render no partial page and never guess what the new fields mean.

One measured wrinkle a reviewer should check: david v1.0.0 itself still answers with
`"schema":1` when the config's `schema_version` is higher, and `david list --json` and
`david graph --json` omit `schema`/`ok` in this build. So the plugin owns the version gate, and
it checks `command` on every response including those two; it does not claim fields that are
not present. david's own field vocabulary is defined by `david --help` and the JSON verbs
there, not by this table.

## 4. Failure modes, written as behaviour

**Question: what does a person see when a read cannot be trusted, and what does the plugin
refuse to do?**

| Condition | What the user sees | What the plugin refuses |
|---|---|---|
| `david` is not on `PATH` | An error naming `david` and `PATH` in the page, and a refusal in the `david --json` envelope — never an empty deck that looks healthy. | Refuses to render from any other source. It does not fall back to a store, a fixture or a cached answer. |
| A repository with no `.david/` | david's own message: `no .david/config.yaml found — fix: run david init in this repository` (exit 2), shown verbatim. | Refuses to create a workspace, guess a docs root or read loose Markdown as items. `david init` is an owner action, not a page action ([PRD](../PRD.md) §5). |
| A workspace whose `schema_version` is newer than the binary | A refusal naming the config's version, the supported version `1` and the workspace root. | Refuses to open the workspace, downgrade the config, rewrite item files or render a partial page. The measured fact is that david v1.0.0 may still answer, so this gate is the plugin's (section 3). |
| A card references an `R#` that does not exist | The ref is marked unresolved on the card and the detail shows `unresolved_ref` with david's `message` and `fix`; `david check --json` supplies the finding with its `file`, `field` and `fix`. | Refuses to invent a placeholder item, create an alias id, or silently drop the reference. `david sync --cards` reports the bad ref as a proposal problem, never a state move. |
| The v0.x store archive is read by nothing | An attempt to point the page at `product.db` or a backup directory says this is an archive, not a workspace, and names the item files in git instead. | Refuses to open, migrate or re-hydrate the archive, and refuses to derive any current fact from it. The store design is kept with its reason — the measured evidence in [PRD](../PRD.md) §1 and [DOC5](DOC5-adoption-ux.md) §1 — not silently dropped. |

## 5. Where the old architecture went

**Question: what became of each v0.x decision?**

| v0.x decision | Fate | Why |
|---|---|---|
| One SQLite store, many projects; schema `PRAGMA user_version` and `MIGRATIONS` | **Superseded — archived, not deleted silently** | The store is the decision PRD §1 argues against with measurements: 2 of 4 unhinted discovery runs, 4 of 4 when pointed at tools at +44% tool calls and 1.8× time; roughly 300 process starts and twelve minutes to adopt one repository, plus three helper scripts and one raw database write. Its record is [DOC8](DOC8-v1.0.0-prd.md) §11; the live truth is the item files. |
| Write-time validation in `model.py` / `set` | **Superseded** | `david validate` checks files against `.david/schema/` and `david set` gates a state move; a second validator would drift from the first. |
| `add` / `set` / `link` / `apply` batch writers | **Deleted** | `david new` scaffolds, `david set` is the only state writer, and other edits are file edits. The batch path existed to amortise ~2 s CLI starts against the store; with files there is no store transaction to amortise. |
| `lint`, `verify`, `scan-prd` | **Kept as behaviour, deleted as code** | `david check` is their home (aliases `lint`, `verify`) with `findings[]` and `check --rev`; the plugin renders, it does not re-run the rules. |
| `sync --apply` and `external_link` rows | **Deleted** | `david sync --cards` prints proposals and writes nothing; a card moves a state toward `in_progress`/`implemented` only, never `verified` ([R12](../requirements/R12-external-links.yaml)). |
| Body on the row, DOC of kind `spec`, `body_ref` and absolute links | **Superseded** | The item file holds its own Markdown; `david show --body --section --max-chars` reads it, and links are relative paths that git and GitHub resolve. The absolute-path ruling only existed because bodies lived outside the repo. |
| Derived status never written to a tracked file (DOC8 §7) | **Superseded** | Owner ruling D15: state is stored per item in strict YAML and gated by `david check`; derived values become proposals and mismatch reports. |
| Store history table and 54 backup files | **Deleted** | Git log and the frozen archive; the count is from DOC8 §2, dated 2026-11-30. |
| Compact one-line output, `trace`, `next`, feature graph, evidence for `passed`, document kind badge | **Kept** | All are read behaviours the PRD carries forward; the page renders david's answers, and [DOC5](DOC5-adoption-ux.md) §7 records why the kill rule stopped growing the agent surface. |
| Desktop page reading `product.db` through GET routes | **Superseded — landed (HP-48)** | The GET routes now call `david ... --json` through `david_client.py`; the store modules are deleted (HP-49), so PRD §2 describes the shipped page. |

## 6. What this document does NOT specify

**Question: where are the rules this page deliberately does not contain?**

All of the following belong to david or to the PRD. Follow the links; do not copy a rule from
one document into another — a restated rule is the second record this migration removed.

- Item fields, required keys and kinds: [`.david/schema/`](../../.david/schema/),
  `.david/guides/items.md`, and `david validate --help`.
- State values, exit conditions and the only state writer: `.david/guides/workflow.md`,
  `.david/guides/reviews.md`, `david set --help`, `david check --help`.
- Evidence syntax, revision resolution and finding severities: `david check --help`,
  `david --help`, `.david/guides/workflow.md`.
- ID allocation and review ordering: `david new --help`, `david list --next-id`,
  `david next --help`, `david review --help`.
- The product's rulings, non-goals and limitations: [the PRD](../PRD.md), especially §3 (the
  boundary), §5 (the workflow loop) and §8 (known limits).
- The desktop layout's behaviour-level detail: [DOC2](DOC2-ui-layout.md). This document says
  which module renders the deck; DOC2 says how the deck behaves.
