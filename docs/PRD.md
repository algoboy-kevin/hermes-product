---
id: DOC9
title: "hermes-product PRD"
kind: prd
summary: "The v1.0.0 narrative: david is the backend that owns the model and the files; this plugin is a viewer and a bridge over david's JSON and owns no product truth."
state: current
links: []
superseded_by: ""
body: ""
---

# PRD: hermes-product (v1.0.0)

## 1. Why this product exists now {#why}

The store-first model was tested against real work and failed in ways that measurement made hard to argue with. Given only a repository, an agent located the product documents in 2 of 4 fresh runs; pointing it at the tools lifted that to 4 of 4, but cost 44% more tool calls and 1.8× the time for no gain in accuracy, and the kill rule said stop growing the agent surface. Bringing one ordinary repository into the store took roughly 300 CLI process starts and about twelve minutes, plus three helper scripts and one raw database write — almost all of it start-up, not work. Because a document was both a repo file and a store row, editing one without re-setting the other drifted; the absolute-path link ruling existed only to paper over bodies hosted outside the repo, and made those links checkout-specific. A store row carried one status across every branch, so a requirement change never appeared in a pull request, and history lived in a table alongside dozens of backup files.

david is the answer to those findings. The model is a set of files in the repository, strict YAML per item with state written in place, and one Go CLI that validates, checks and reads them. The store, the write-planning verbs and the second copy are gone. What follows is not the story of a database behind a plugin; it is the story of a plugin that sits in front of david.

## 2. What this product is {#what}

This plugin is a viewer and a bridge, not a backend. It calls `david status`, `david list`, `david show`, `david trace`, `david next` and `david check` with `--json`, and renders the answers in the desktop deck: navigation across kinds, cards grouped by state, the feature graph, the docs deck with its filters and badges. It maps david item ids onto kanban cards so a card leads to the entry behind it. Every fact on the page comes from david's answer at read time; the plugin caches nothing as truth and writes nothing back. Its two jobs are to make david's model legible on a page and to carry a card reference into david's view of an item.

## 3. What it refuses to own {#boundary}

This is the boundary that keeps the pivot from being quietly reversed. For each thing the plugin will not build, a david verb already does it:

| Refusal | What would go wrong here | david owns it instead |
|---|---|---|
| No schema of its own | A second definition of a valid item would drift from the real one. | `david validate` checks each item file against the schemas shipped in `.david/schema/`. |
| No `lint` | A second set of rules would disagree with the first. | `david check`, aliased as `lint` and `verify`, reports references, ids, cycles, gates and evidence. |
| No `apply` | A plan-then-apply path is a second writer of the model. | `david set` is the only state writer and gates the move; `david new` scaffolds items. |
| No `sync --apply` | Card movement must never write state on its own. | `david sync` prints proposals and writes nothing; `david set` writes the accepted one. |
| No body storage | A stored copy of the prose is the drift this migration removes. | Text stays in the item files; `david show --body` returns it, bounded by `--section` and `--max-chars`. |
| No second state column | A UI-held status would contradict the file. | State lives in each item's strict YAML; `david set` writes it and `david check` decides derived states. |

A control that would perform any of these is out of scope by construction: the page shows the command that changes a thing, it does not run a write on the user's behalf.

## 4. Requirements {#requirements}

The 25 requirements below are the delivered corpus ported into individual item files. The middle column is a reading aid, not the requirement — the file is. A retired row records what v0.1 did, not what this product does now.

| R# | In one line | Item file | State |
|---|---|---|---|
| R1 | A project is the scope for identifiers, links and queries. | [R1-one-store-many-projects.yaml](requirements/R1-one-store-many-projects.yaml) | retired in v1.0.0 |
| R2 | Entries are created and revised through commands that check the payload first. | [R2-create-and-edit-entities.yaml](requirements/R2-create-and-edit-entities.yaml) | retired in v1.0.0 |
| R3 | Links connect entries freely but never point at unknown or retired ids. | [R3-link-entities.yaml](requirements/R3-link-entities.yaml) | retired in v1.0.0 |
| R4 | A state move is refused until its exit condition holds, with the gap named. | [R4-enforced-status-rules.yaml](requirements/R4-enforced-status-rules.yaml) | retired in v1.0.0 |
| R5 | One line per item is the default; detail comes only on request. | [R5-compact-output.yaml](requirements/R5-compact-output.yaml) | retired in v1.0.0 |
| R6 | One item names everything connected to it across layers and cards. | [R6-trace.yaml](requirements/R6-trace.yaml) | retired in v1.0.0 |
| R7 | The next work is ranked by priority and dependency, with blocked items left out. | [R7-next-work.yaml](requirements/R7-next-work.yaml) | retired in v1.0.0 |
| R8 | Gaps in traceability are reported with a severity, and errors fail the command. | [R8-lint.yaml](requirements/R8-lint.yaml) | retired in v1.0.0 |
| R9 | Feature dependencies stay acyclic, allow optional edges and reveal the critical path. | [R9-feature-graph.yaml](requirements/R9-feature-graph.yaml) | retired in v1.0.0 |
| R10 | Reference documents attach to any entry, summarized by default and read in slices. | [R10-supporting-documents.yaml](requirements/R10-supporting-documents.yaml) | retired in v1.0.0 |
| R11 | Bracketed ids in the PRD and supporting docs are indexed and broken ones flagged. | [R11-prd-references.yaml](requirements/R11-prd-references.yaml) | retired in v1.0.0 |
| R12 | Cards attach to entries and nudge execution status one-way, never to verified. | [R12-external-links.yaml](requirements/R12-external-links.yaml) | retired in v1.0.0 |
| R13 | A project round-trips through plain text without loss. | [R13-text-export-and-import.yaml](requirements/R13-text-export-and-import.yaml) | retired in v1.0.0 |
| R14 | Tool guidance appears inside a project and nowhere else. | [R14-agent-guidance.yaml](requirements/R14-agent-guidance.yaml) | retired in v1.0.0 |
| R15 | Entries may name code paths, and unaccounted code and documents are reported. | [R15-code-references.yaml](requirements/R15-code-references.yaml) | retired in v1.0.0 |
| R16 | The plugin's own docs follow the model's markdown shape for a mechanical import. | [R16-documents-first.yaml](requirements/R16-documents-first.yaml) | retired in v1.0.0 |
| R17 | One page reaches every view, with project switching and a rendered PRD landing. | [R17-desktop-navigation.yaml](requirements/R17-desktop-navigation.yaml) | live |
| R18 | Entry kinds appear as state-filterable cards; features offer a graph toggle. | [R18-card-views-by-state.yaml](requirements/R18-card-views-by-state.yaml) | live |
| R19 | Two more document kinds join the enum and show up in the unknown-kind refusal. | [R19-document-kinds-for-release-notes-and-run-logs.yaml](requirements/R19-document-kinds-for-release-notes-and-run-logs.yaml) | retired in v1.0.0 |
| R20 | The Docs deck gets a kind filter after the state tabs, defaulting to All. | [R20-docs-deck-kind-filter.yaml](requirements/R20-docs-deck-kind-filter.yaml) | live |
| R21 | Items record whether they came from the owner, a derivation or an import. | [R21-provenance-of-requirements-features-and-specs.yaml](requirements/R21-provenance-of-requirements-features-and-specs.yaml) | retired in v1.0.0 |
| R22 | A ready or running card that cites no entry is flagged. | [R22-lint-a-ready-card-that-cites-nothing.yaml](requirements/R22-lint-a-ready-card-that-cites-nothing.yaml) | retired in v1.0.0 |
| R23 | A card finished without first passing through review is flagged. | [R23-lint-a-card-completed-without-review.yaml](requirements/R23-lint-a-card-completed-without-review.yaml) | retired in v1.0.0 |
| R24 | Listing by phase narrows requirements and features to one release label. | [R24-list-a-release-s-scope-by-phase.yaml](requirements/R24-list-a-release-s-scope-by-phase.yaml) | retired in v1.0.0 |
| R25 | Every document card carries a kind badge in the shared pill, a colour per kind. | [R25-document-kind-badge-on-every-document-card.yaml](requirements/R25-document-kind-badge-on-every-document-card.yaml) | live |

Each row resolves to a real item file; `david check` is the proof that none of them is a dangling reference.

## 5. The workflow loop {#workflow}

Three moments, and the plugin's role at each:

- **Once, when a repository joins david.** `david init` writes the workspace config, the schemas and the managed AGENTS.md block, with the owner's approval attached to that run. The plugin initialises nothing: it discovers an existing workspace by its config and remembers the path so the page can open it. It adds a way in, not another workspace.
- **Per version.** A release is a phase label on items, not a copy of them. `david list --phase` shows what is in the release and `david check --rev` says whether evidence still resolves there. The UI renders that answer as a deck and keeps the phase filter visible; it does not tag, freeze or duplicate items for the release.
- **Per task.** `david next` picks one action, `david show` and `david trace` supply the item and its neighbours, and the worker edits the files its card names. The UI surfaces the next action and the connected tree and links the card to the item id; it neither picks the work nor records progress. When a card closes, `david sync` proposes state moves and `david set` writes the accepted one after the gate; the page displays the proposal but never applies it.

## 6. Success measures we can actually run {#success}

- **Adoption cost.** Bring an existing repository into david and record wall clock and process starts. The store-first baseline is about 300 starts and twelve minutes for one repository; the measure is a rerun on a copy, not a promise made in advance.
- **Agent discovery.** Re-run the HP-11 protocol: fresh sessions given only the repository and a task, scored on whether they read the right requirement before editing. Baseline 2 of 4 unhinted and 4 of 4 when pointed at the tools; target 4 of 4 with no hint, with call cost reported next to accuracy so a correct answer bought with more calls is not counted as a win.
- **One fact, one place.** Count sentences that appear in this document and also verbatim in a requirement's `statement:` or a criterion's `text:`. The target is zero, and the comparison is rerun whenever this file changes.

## 7. Non-goals {#non-goals}

- Rebuilding any david verb inside the plugin. If the page needs a capability david lacks, it belongs in david.
- A second store: no product database, no cache held as truth and no export or import step keeping a copy elsewhere.
- Cross-repository product references: an item names files in its own workspace only, and a sibling project is not addressable from here in v1.0.0.

## 8. Known limitations at v1.0.0 {#limitations}

- david's PRD is a singleton. It carries an id in front matter for schema reasons but is not registered as an addressable item — asking `david show` for that id returns `unresolved_ref` — so no requirement, card or review can cite the PRD by id.
- Fourteen criteria of the desktop requirements (R17, R18, R20 and R25) are `waived` rather than machine-passed on the owner's 2026-11-25 acceptance, recorded in `docs/reviews/REV1-owner-acceptance-desktop-page.md`. Those requirements stay done; a later release wanting machine proof adds the assertions and flips them.
- The managed AGENTS.md block is present (HP-53); `david check` no longer reports `agents_block_missing`. `david init` owns that block; the plugin does not write it.
- The desktop page reads david's `--json` through `david_client.py` and the read-only GET routes (HP-48). HP-49 deleted the store modules and the agent tool surface, so section 2 describes the shipped behaviour.
