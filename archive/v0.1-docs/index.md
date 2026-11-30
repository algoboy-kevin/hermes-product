> **Archived v0.1 aggregate. Do not edit.** Replaced in v1.0.0 by the per-item files under docs/ (requirements/, features/, specs/, supporting/, PRD.md); the item files under `docs/` are the truth.
> Kept only for history; nothing here is managed by david.

# Index

Registry of every ID. A reference that is not here is broken ([S6](specs/S6-markdown-conventions.md)).

## PRD

- [PRD](PRD.md) | draft | hermes-product requirements document

## Requirements ([requirements.md](requirements.md))

| ID | Status | Priority | Phase | Title |
|---|---|---|---|---|
| R1 | draft | must | mvp | One store, many projects |
| R2 | draft | must | mvp | Create and edit entities |
| R3 | draft | must | mvp | Link entities |
| R4 | draft | must | mvp | Enforced status rules |
| R5 | draft | must | mvp | Compact output |
| R6 | draft | must | mvp | Trace |
| R7 | draft | must | mvp | Next work |
| R8 | draft | must | mvp | Lint |
| R9 | draft | should | mvp | Feature graph |
| R10 | draft | must | mvp | Supporting documents |
| R11 | draft | should | mvp | PRD references |
| R12 | draft | should | v1.1 | External links |
| R13 | draft | must | mvp | Text export and import |
| R14 | draft | should | mvp | Agent guidance |
| R15 | draft | could | growth | Code references |
| R16 | draft | must | docs | Documents first |
| R17 | draft | should | v1.1 | Desktop navigation |
| R18 | draft | should | v1.1 | Card views by state |

## Acceptance criteria ([acceptance.md](acceptance.md))

A1 to A33, all `not_run`; each belongs to exactly one requirement (see the Req column).

## Features ([features.md](features.md))

| ID | Status | Title |
|---|---|---|
| F1 | planned | Projects and store |
| F2 | planned | Entities and validation |
| F3 | planned | Links and feature graph |
| F4 | planned | Trace, next, lint and PRD scan |
| F5 | planned | Supporting documents |
| F6 | planned | Text export and import |
| F7 | planned | External links (kanban) |
| F8 | planned | Agent guidance |
| F9 | planned | Code references and coverage |
| F10 | in_progress | Markdown documents (this repo) |
| F11 | planned | Desktop page |

## Specs

| ID | Status | Title |
|---|---|---|
| S1 | draft | [Data model](specs/S1-data-model.md) |
| S2 | draft | [Status rules and lint](specs/S2-status-and-lint.md) |
| S3 | draft | [Text export and import](specs/S3-text-export.md) |
| S4 | draft | [Tool behavior (for the LLM)](specs/S4-tool-behavior.md) |
| S5 | draft | [External links (kanban and others)](specs/S5-external-links.md) |
| S6 | draft | [Markdown conventions (documents-first phase)](specs/S6-markdown-conventions.md) |

## Supporting documents

| ID | Kind | Status | Summary |
|---|---|---|---|
| DOC1 | research | current | [Lessons from an earlier feature-graph prototype](supporting/DOC1-lessons-from-feature-graph.md) |
| DOC2 | design | current | [Desktop page layout](supporting/DOC2-ui-layout.md) |
| DOC4 | research | current | [Agent test results (HP-11 pilot)](supporting/DOC4-agent-test-results.md) |
| DOC5 | design | current | [v-next input: adoption UX and the entity body model](supporting/DOC5-adoption-ux.md) |
