---
id: DOC8
title: "hermes-product v1.0.0 PRD (draft)"
kind: design
summary: "Draft PRD for v1.0.0: product knowledge moves from SQLite into repo files (YAML requirements, Markdown features/specs/docs), CLI reduced to init, validate, check, sync and display, desktop page read-only. Holds model, migration plan, pending requirements, open decisions."
state: current
links: []
body: ""
---

# PRD: hermes-product v1.0.0 — repo-native product knowledge

Version 1.0.0, draft for owner review, 2026-11-30. On approval this replaces the v0.1 PRD ([DOC3]) as the
project's PRD. Nothing here is recorded as R#/F#/S# yet: section 13 names the requirement work as pending.

## 1. Summary {#summary}

v1.0.0 moves a project's product knowledge out of a Hermes-owned SQLite store and into the repository it
describes. Requirements (with their acceptance criteria) are YAML, one file each; features, specs and
supporting documents are Markdown with YAML front-matter; the PRD stays Markdown. The plugin stops being a
database behind a CLI and becomes a workspace reader, the way VS Code reads the folder you open: no store,
no export step, no second copy.

The CLI shrinks to five jobs: initialise a workspace, validate files, check the whole workspace, sync derived
state from kanban and git, and display. The desktop page is a read-only viewer. Agents and humans change
the model by editing files with the tools they already use.

## 2. Problem {#problem}

- **Agents look in the repo, and v0.x keeps the documents elsewhere.** Documents live in
  `~/.hermes/product/product.db`. An agent that is not pointed at the tools does not find them: unhinted
  discovery succeeded in 2 of 4 runs, hinted in 4 of 4 ([DOC4]). v0.x answers with three compensating
  mechanisms (a registered skill, a conditional prompt section, a contract line on every task: [R14]).
  Owner, 2026-11-30: subagents finding documents in the repo "is the nature that hard to change".
- **Authoring cost.** Adopting one real repository (gmd) took about 300 process starts, about 12 minutes, three
  helper scripts outside the tool and one raw SQL write ([DOC5], section 1). Each CLI call pays roughly 2 s of
  start-up before it touches the store; `apply` plans exist to avoid that, not because the work needs them.
- **Two copies.** A document is a repo file and a store copy; editing one without re-setting the other drifts.
  The absolute-path link ruling (cards HP-39 and HP-40) exists only because bodies are hosted outside the repo,
  and it makes them checkout-specific.
- **Not branch-aware, not reviewable.** A store row has one status for every branch; a requirement change never
  appears in a pull request; history is a table plus 54 backup files in `~/.hermes/product` (count on 2026-11-30).
- **One store, one writer path.** Parallel subagents cannot own separate entries the way they own separate
  files, so write boundaries (one owner per file) cannot be expressed.

## 3. Users {#users}

| Role | Needs |
|---|---|
| Product owner (human) | Read and rule on the PRD, requirements and status in one place; review changes as a diff. |
| Coding agent / subagent | Find what to build and how it is verified by reading the repo; know exactly which files it may edit. |
| Reviewer (human or LLM) | Trace a change from commit to requirement to evidence, on the branch under review. |
| Viewer (desktop page) | See every registered project without a database or a running service. |

## 4. Goals {#goals}

1. The repository is the single source of truth: git-tracked files under the docs root plus one small config
   directory. No database, no export or import step.
2. A subagent finds the product documents by doing what it does anyway, reading the repo; tools are optional.
3. One item, one file: one write boundary, one diff, one owner, one `git log`.
4. Declared versus derived: files hold decisions and evidence records; progress (in progress, implemented,
   shipped) is computed and never stored in a tracked file.
5. A small CLI (init, validate, check, sync, display) in which no verb writes a requirement, criterion, feature
   or spec file, apart from `init` creating the skeleton and the one-time migration.
6. Keep what worked: compact output ([R5]), trace, next, lint ([R6] [R7] [R8]), kanban derivation, the desktop
   page, the evidence rule for `passed`.
7. Migrate the four live projects without losing an entity, link, evidence quote, body or owner ruling.

## 5. Non-goals {#non-goals}

- No spec framework or slash-command workflow (Spec Kit, OpenSpec, BMAD). The model and ID scheme stay ours;
  ideas are borrowed (section 15), tools are not.
- No write verbs: no `add`, `set`, `link`, `unlink`, `apply`, `import`, `export`, `adopt`. Editing is editing a file.
- No daemon, no product database, no cache that holds truth. The derived-state cache is rebuildable and gitignored.
- No hosting and no multi-user server: git is the sharing layer.
- Not a task tracker (kanban stays, [R12]) and not a wiki.
- No editor extension or language server in 1.0.0. JSON Schemas ship so an editor with a YAML extension validates
  the files without the plugin.
- No cross-repository references in 1.0.0 (open decision D7).

## 6. The model: a workspace, like VS Code {#model}

| VS Code | hermes-product v1.0.0 |
|---|---|
| The folder you open is the workspace | The repository root is the workspace |
| `.vscode/settings.json` | `.product/product.yaml`, committed |
| JSON Schemas validate files as you type | `.product/schema/*.json`; `validate` runs the same schemas |
| Per-user workspace state outside the repo | `.product/state.json`, gitignored, rebuildable |
| Recent-workspaces list | The page remembers opened repos in `~/.hermes/product/workspaces.json` (paths only) |
| Extensions read files and never own them | CLI, agent tools and page read files and never own them |
| The workspace is found from where you are | The nearest ancestor holding `.product/product.yaml`, as git finds `.git` |

Layout:

```
<repo>/
  .product/
    product.yaml        slug, name, docs_root, kanban boards, phases
    schema/             one JSON Schema per file type (written by init, version-stamped)
    state.json          derived cache (gitignored)
  docs/                 the docs root (configurable, default docs)
    PRD.md
    requirements/R14-reconnect-on-feed-drop.yaml    requirement with its criteria nested
    features/F8-agent-guidance.md                   YAML front-matter, prose below
    specs/S4-tool-behavior.md                       YAML front-matter, contract text below
    supporting/DOC5-adoption-ux.md                  front-matter: kind, summary; body below
```

Rules:

1. **One item, one file.** The filename is `<ID>-<slug>.<ext>`; the ID is also written inside the file and
   `validate` fails on a mismatch. The slug is cosmetic and may change without changing identity.
2. **Requirements are YAML and carry their criteria.** Criteria are nested and scoped to their requirement
   (`R14.1`, `R14.2`): a criterion cannot exist without its requirement, no parent link can dangle, and the pair
   has one owner. Owner ruling 2026-11-30 (D1): `R14.1` lives inside the file of `R14`; there is never a file per criterion. Features, specs and documents are Markdown with front-matter so their prose is first-class.
3. IDs are never reused or renumbered; a retired item stays with a retired status (carried from [S1]).
4. **Links are fields written on the child** (requirement names its features and specs; spec names its
   requirements; feature names what it needs). Reverse links are derived. There is no link table.
5. **Links between documents are relative paths.** Git, GitHub and the viewer all resolve them. This replaces the
   absolute-path ruling of 2026-11-25, which applied only to bodies hosted outside the repo.
6. The registry is the directory listing; there is no hand-kept `index.md`. Views come from `display`.
7. Small files only on purpose: a worker reads one requirement in a few lines, not a registry.

## 7. Declared versus derived {#state}

> SUPERSEDED in part by owner ruling D15 (2026-11-30, round 6): states are stored per item in strict YAML and gated by `check`; the "derived, never written" column below no longer holds. Kept as the record of the earlier design.

| Item | Declared in the file (a decision or a record) | Derived, never written to a tracked file |
|---|---|---|
| Requirement | priority, phase, rationale, origin, `draft`, `approved` or `dropped` with reason | `in_progress` while a ready or running card cites it; `done` when every criterion is passed or waived |
| Criterion | text, `not_run`, `passed`, `failed` or `waived`, evidence quote, evidence level | whether the quote resolves at the revision under check |
| Feature | layer, `planned` or `cut` with reason, needs, paths, infra | `in_progress` (live card), `shipped` (every linked requirement done, read from `main`) |
| Spec | `draft`, `approved` or `superseded` with `superseded_by` | `implemented` (card done), `verified` (its criteria pass) |

- Files are in git, so "done on `main`" and "done on `development`" are different, answerable questions
  (`check --rev main`). v0.x had one status for all branches.
- Rules carried unchanged: a finished card is evidence, not proof, and nothing derives `verified` except criteria
  with evidence; `passed` needs evidence in the form `"quote" -- path:line` that must resolve at the revision;
  evidence level (`none`, `unit`, `integration`, `staging`, `production`) stays; a UI criterion is passed only on
  the owner's approval. `in_progress` is only ever set while a card touching the item is ready or running.
- The exact state machines and exit conditions move into a spec (pending S#); [S2] is the starting point.

## 8. CLI contract {#cli}

| Verb | What it does | Writes |
|---|---|---|
| `init` | Create `.product/` (config, schemas, gitignore), the docs skeleton and the fixed AGENTS.md block (section 12); refuse to overwrite product files; idempotent; `--dry-run` previews, `--no-agents-md` skips the block. `init --from-store <slug>` is the one-time v0.x migration (section 11) | files, once; the AGENTS.md block between its markers |
| `validate [paths]` | Per file, no cross-file knowledge: parses, schema (required fields, enums, ID equals filename, nested criteria shape). Fast enough for an editor, hook or agent loop | nothing |
| `check [--rev R] [--diff BASE]` | The whole workspace: references resolve, duplicate IDs, dependency cycles, status gates, evidence resolves at the revision, the [S2] lint set (thin summary, status in body, orphans), card checks. `--diff BASE` lists the requirement, criterion, feature and spec files changed since BASE and the cards that name them | nothing |
| `sync [--write]` | Keeps what v0.x `sync` shows the PM: read the kanban boards named in config (read-only) and git; show what the cards imply for each requirement, feature and spec (cards found, forward status moves, the reconcile block of [S5]); recompute derived state and write `.product/state.json`. `--write` additionally regenerates generated regions inside docs (such as the feature graph block), and nothing else | the cache; marked regions only with `--write` |
| `show`, `list`, `trace`, `next`, `graph` | Display, in the compact one-line form of [S4]; `--json`; `show --body --section H --max-chars N` stays bounded; `list --phase vX`; `list R --next-id` | nothing |

- `validate` and `check` exit non-zero on any error and name the file, the field and the fix.
- **Owner ruling 2026-11-30 (D2, D3): every current capability that helps the PM understand the current situation
  stays.** Nothing read-only is lost. Whether `lint`, `verify` and `scan-prd` remain as verbs, or become aliases or
  options of `check`, is a design decision for the technical lead (card HP-42), with output unchanged.
- The agent tools (`product_show`, `product_trace`, `product_next`, `product_lint`, `product_list`) stay, read-only,
  with the same compact output, now backed by files.
- Gone: the verbs that write the model: `add`, `set`, `link`, `unlink`, `apply`, `import`, `export`, `import-md`,
  `adopt`, `fold-docs`, and `project` (replaced by workspace discovery). `doc read` is covered by `show --body`.
- About half of the plugin's 10.4k lines of Python serve the store and its write paths: `store`, `export`,
  `importmd`, `adopt`, `fold`, `apply_plan`, `dryrun` and `migrate_fg` are 5,240 lines (counted 2026-11-30).

## 9. Kanban and git {#kanban}

- `product.yaml` lists the boards. No link rows are stored; `sync` parses each card's `product: F3 R21` header
  line on every run, exactly the convention in use today.
- Derived from cards: ready or running gives `in_progress`; done gives `implemented`; nothing gives `verified`
  ([R12], [S5]). The card checks ([R22] [R23]) become `check` rules.
- Drift guard: `check --diff BASE` flags a requirement or criterion file that changed on a branch and that no card
  names. This closes the hole where a subagent edits its own acceptance to pass.
- Evidence is checked at a git revision, as `verify` does today.

## 10. Viewer {#viewer}

The desktop page becomes read-only over files: GET routes only, workspace read on request (modification-time
check, no daemon), a list of registered workspaces. Every current view stays: navigation, card views by state, the
docs deck with kind filter and badges, the feature graph ([R17] [R18] [R20] [R25]). "Open" hands a file to the
editor; the page never saves. Relative links in bodies resolve against the file they sit in.

## 11. Migration {#migration}

Live corpus (live rows by `hermes product list`, 2026-11-30; the store is 2 MB):

| Project | R | A | F | S | DOC |
|---|---|---|---|---|---|
| gmd | 50 | 53 | 48 | 30 | 19 |
| gms | 28 | 70 | 16 | 64 | 49 |
| hermes-ops | 41 | 108 | 13 | 8 | 4 |
| hermes-product | 25 | 44 | 14 | 7 | 7 |
| Total | 144 | 275 | 91 | 109 | 79 |

About 700 files across four repositories.

- `init --from-store <slug>` reads the v0.x store and writes the files. IDs are preserved (`R14`, `F8`, `S4`,
  `DOC5`); criteria are nested (`R14.1`) and keep their old number as `aka: A23` so existing citations still
  resolve; bodies are copied byte for byte, with absolute links rewritten to relative; `origin`, `status_reason`,
  evidence, evidence level, `paths`, `phase`, `hypothesis_ref`, `legacy` are preserved; a stored `done` or
  `shipped` is not copied, because it is derived (section 7).
- **Acceptance per project:** entity counts equal by kind; link sets equal; every body hash equal after the link
  rewrite; `validate` clean; `check` reports no error that v0.x `lint` did not already report, and every new warning
  is explained.
- **Not carried:** the history table (git log replaces it); `external_link` rows (config plus card header lines
  replace them; any non-kanban row is reported at migration); apply plans. The frozen v0.x store and its export
  stay as the archive (`~/.hermes/product-backups`, the private baseline repo).
- **Order:** hermes-product first (lowest risk, as the release workflow already prescribes), then gmd, gms,
  hermes-ops. The v0.x plugin stays installed until all four verify. v1.0.0 refuses to open a v0.x store as if it
  were a workspace.

## 12. Agent guidance and process conventions {#agents}

- Agents orient by reading the docs root and `.product/product.yaml`. The registered skill shrinks to layout,
  schema, how to edit, and when to run `validate` and `check`; the prompt section and the `Product: <slug>` contract
  line collapse to a workspace pointer.
- **Write boundaries.** A worker brief names the exact requirement, criterion, feature and spec files it may edit.
  The default is none: product files are PM-owned (the owner's role split) and implementation workers edit code
  and tests. `check --diff` enforces this at the close gate.
- **Conventions that change with this release** (delivery work, not optional): the `product-management` skill and its
  `product-plugin.md` reference; `product-versioning` (apply plans and the baseline export give way to git tags);
  `product-issues` recording steps (file edits, not `apply` plans); `close_card.py`; the plugin's `using-product`
  skill. The standing rule that code repos hold only code, README and config is superseded for the docs root if this
  PRD is approved (D8).
- **A fixed AGENTS.md block (owner direction 2026-11-30, D13).** Every repository carries the same managed block in
  its `AGENTS.md`, written from one template that ships with the plugin. A subagent that has only the repository,
  with no brief beyond its task, must be able to navigate the docs and the requirement, criterion, feature and spec
  files from that block alone: where things live, how IDs and nested criteria work, how to find "what does X
  require" and "what verifies it", what it may edit (default: no product file), how to edit one correctly, and which
  status values it must never write. The block is project-agnostic (the project's own facts stay in
  `.product/product.yaml`), delimited by markers so repo-specific text can sit around it, and verified by `check`
  against the template hash so it cannot drift. It must work without any tool: file-listing and search recipes
  first, CLI shortcuts second. **`init` provides it** (owner ruling 2026-11-30): initialising a workspace writes the block
  into the repository's `AGENTS.md`, creating the file if it is absent and otherwise inserting or refreshing only the
  text between the markers, never touching anything outside them, and it says so in its output. The owner runs
  `init`, so that run is the approval; `init --dry-run` shows the change first and `--no-agents-md` skips it. When an
  agent (not the owner) runs `init`, it shows the dry run and waits for the owner's go (standing rule: AGENTS.md
  writes need approval). Known
  limit: a `delegate_task` child does not
  load `AGENTS.md` by itself (owner standing rule 4); the design must cover that case (conditional prompt section,
  one-line pointer in the worker contract).

## 13. Scope and pending requirement work {#scope}

Proposed slices, in order; the owner rules on order and lanes.

| Slice | Contents | Notes |
|---|---|---|
| A | File loader, schemas, `validate`, display verbs and the agent tools, at parity with v0.x reads | Pure core first (no CLI wiring), then wiring |
| B | `check`: the [S2] lint set, evidence at a revision, diff guard | |
| C | `sync` and the derived-state cache, reusing the kanban reader | |
| D | `init` and `init --from-store`; migration proven on all four projects | |
| E | Viewer re-pointed to files; workspace list; relative-link resolution | Independent lane (UI) |
| F | Skills, conventions, close gate, baseline retirement | PM work |

Pending requirement work (named, not recorded: no IDs until the owner says build it):

1. The system shall find the workspace from the nearest ancestor holding `.product/product.yaml` and shall never create one except through `init`.
2. The system shall read each requirement, criterion, feature and spec from exactly one file whose name starts with its ID.
3. When `validate` runs, the system shall report every file that fails its schema with path, field and fix, and exit non-zero.
4. When `check` runs, the system shall report unresolved references, duplicate IDs, cycles and status-gate violations.
5. The system shall never write derived status into a tracked file.
6. When `check --rev R` runs, the system shall resolve each passed criterion's evidence quote at revision R.
7. When `check --diff BASE` runs, the system shall list changed product files and the cards that name them, and flag any that no card names.
8. When `sync` runs, the system shall derive `in_progress` and `implemented` from the cards named in config and never derive `verified`.
9. The display verbs shall print the same compact lines as v0.x for the same corpus (output diffed on the migrated projects).
10. `init` shall be idempotent and shall refuse to overwrite existing files.
11. `init --from-store` shall meet the migration acceptance in section 11 for each project.
12. The viewer shall expose no route that writes, and shall open any registered workspace.
13. No verb shall create, open or write a product database. The only SQLite access left is read-only: the kanban boards' databases (read through a private copy, as the v0.x kanban reader does) and, during migration only, the legacy v0.x store.
14. The plugin shall ship one JSON Schema per file type so a YAML-aware editor validates without it.
15. A fresh session given only the repository shall find the right requirement file without a hint (measured, section 14).
16. The plugin shall ship one fixed AGENTS.md block, identical in every repository, that lets an agent with no other briefing navigate the docs and the requirement, criterion, feature and spec files, and `check` shall report a block that differs from the template.
17. When `init` runs, the system shall write or refresh the AGENTS.md block between its markers, shall create `AGENTS.md` if it is absent, shall not alter any text outside the markers, and shall report what it wrote.

Fate of the v0.x requirements:

| v0.x requirement | Fate in v1.0.0 |
|---|---|
| [R1] One store, many projects | Dropped: one workspace per repository |
| [R2] Create and edit entities | Changed: files are edited directly; `validate` replaces write-time validation |
| [R3] Link entities | Changed: links are fields on the child file |
| [R4] Enforced status rules | Changed: enforced by `check`, not at write time |
| [R5] Compact output | Kept |
| [R6] Trace | Kept |
| [R7] Next work | Kept |
| [R8] Lint | Kept, as `check` |
| [R9] Feature graph | Kept |
| [R10] Supporting documents | Changed: Markdown files with front-matter |
| [R11] PRD references | Kept, as a `check` rule |
| [R12] External links | Changed: boards in config, card header lines, no link rows |
| [R13] Text export and import | Dropped: git is the copy |
| [R14] Agent guidance | Changed: the repo layout is the guidance; the skill shrinks |
| [R15] Code references | Kept |
| [R16] Documents first | Superseded: the docs-first phase becomes the product |
| [R17] Desktop navigation | Changed: reads files |
| [R18] Card views by state | Changed: reads files |
| [R19] Document kinds | Kept, as front-matter `kind` |
| [R20] Docs deck kind filter | Changed: reads files |
| [R21] Provenance | Kept |
| [R22] Lint a ready card that cites nothing | Kept, as a `check` rule |
| [R23] Lint a card completed without review | Kept, as a `check` rule |
| [R24] List a release's scope by phase | Kept |
| [R25] Document kind badge | Changed: reads files |

## 14. Success measures {#success}

- **Unhinted discovery.** Fresh sessions given only the repository path and a task: the share that read the right
  requirement file before editing. v0.x baseline 2 of 4 unhinted ([DOC4]); target 4 of 4; measured by an agent
  test card before the cut.
- **Unbriefed navigation.** Fresh sessions given ONLY the repository (the AGENTS.md block present, no navigation
  hints in the task) answer five fixed questions correctly from files: what does a named requirement say, what
  verifies it, what depends on a named feature, what is in release vX, which files may I edit for this card. The
  five questions and their answer keys are written before the run. Baseline v0.x: not measured.
- **Adoption cost.** Bringing a repository's Markdown into the model needs no per-entity CLI call. v0.x baseline
  about 300 process starts and 12 minutes ([DOC5]); measured by redoing one adoption on a copy.
- **Migration parity** on all four projects, by the acceptance in section 11: zero lost entities, links, evidence
  quotes or bodies.
- **One decision, one file.** Changing one requirement's status or one criterion's evidence changes one file in
  `git diff`.
- **Speed.** `validate` and `check` wall-clock on gms (the largest corpus, about 160 files) are recorded at the cut,
  against the v0.x per-call start-up of about 2 s. No target is promised before it is measured.
- **No product database.** A test asserts that no verb opens a product database; the only SQLite opened is the kanban
  board copy (read-only) and, in `init --from-store`, the legacy store (read-only).

## 15. Prior art {#prior-art}

Searched 2026-11-30; read from project pages and README snippets, not code-reviewed. Spec Kit, OpenSpec, Kiro and
BMAD keep specs as files in the repo and review them in pull requests. Borrowed ideas only:

| Idea | From | Used here |
|---|---|---|
| Specs reviewed as files in the PR | all of them | the whole model |
| Link requirements to code and tests, report drift | wingman-spec (`drift`, `@spec` anchors) | code references ([R15]); `check --diff` |
| A criterion with a runnable check, evidence that goes stale | codex-spec | evidence resolved at a revision |
| Coverage proof: every requirement assigned | liminal-spec | `check` coverage rules |
| No two tasks write the same file | aws-samples agent-team, Addy Osmani | per-file write boundaries |
| Out-of-scope and open questions are explicit | alfred | non-goals and open decisions in every spec |

Not adopted: slash-command workflows, change-folder deltas, role personas.

## 16. Risks {#risks}

| Risk | Mitigation |
|---|---|
| Hand-written status rots again | Derived status is never written to a tracked file; `status_in_body` lint stays |
| Write-time guards are gone (v0.x refused illegal moves in `set`) | Errors surface at `validate` and `check`; the close gate and a pre-commit hook run both. This is a real loss of immediacy |
| Agents write malformed YAML | Schemas, errors that name file and fix, worked examples in the skill; editors validate from the shipped schemas |
| Parallel workers collide on an ID | One file per ID turns a collision into a git add/add conflict; `check` reports duplicates; criteria IDs are scoped to their requirement; `list --next-id` |
| An agent never loads the AGENTS.md block (a `delegate_task` child does not load `AGENTS.md`; Claude Code reads `CLAUDE.md`, unverified for `AGENTS.md`) | The block is the floor, not the only channel: conditional prompt section inside a workspace, a one-line pointer in the worker contract, and the file layout itself. The design must say which channels cover which agent, and measure the unbriefed run |
| Product text enters git: trading-strategy text would be pushed with its repository | `init` prints the remote's visibility; private repositories only; the existing private-content scan applies before any public push |
| Large bodies are read whole (the store had bounded `--section` reads) | `show --body --section` stays; a `large_body` lint threshold is set after measuring (one 84 KB spec exists) |
| The migration reverses a standing owner ruling (repos hold only code, README, config; gms markdown was deleted after folding into the store) | Decision D8, taken explicitly before any migration |
| Regressions in the kept half of the plugin while the store half is removed | Output parity test on the migrated corpus; dogfood on hermes-product first |

## 17. Open decisions {#open}

Rulings of 2026-11-30: D1, D2, D3, D8 and D11 are ruled (marked RULED). D4 to D7, D9, D10 and D12 were not ruled; the PM
default stands unless the owner objects.

| # | Decision | PM default |
|---|---|---|
| D1 | Criterion IDs: nested `R14.1`, or global `A23` | RULED: nested, and the criterion lives in the same file as its requirement. The old number is kept as `aka` |
| D2 | `validate` and `check` as two verbs | RULED: keep the verbs the owner named and keep every current capability that helps the PM understand the situation; verb shapes are for the technical lead (HP-42) |
| D3 | Meaning of `sync` ("RFAS sync") | RULED: same as D2. `sync` keeps showing the PM what the boards imply; derived state is recomputed, decisions are never written |
| D4 | Allocating new IDs without a write verb | `list R --next-id`; duplicates caught by `check` and by git |
| D5 | History | Not carried; git log plus the frozen v0.x archive |
| D6 | `DOC#` IDs | Kept for migrated documents; new documents are referenced by path, kind in front-matter |
| D7 | Cross-repository references (`gms:F3`) | Out of 1.0.0; revisit when a second real project needs one |
| D8 | Superseding the rule that code repos hold no product documents | RULED: yes. Subagents go to the repo by nature, so once v1.0.0 is ready the documents are migrated from the Hermes store back into each repository (gms, gmd, hermes-ops, hermes-product) |
| D9 | An `adopt` verb for repos with free-form briefs | None; `validate` names what front-matter a file lacks |
| D10 | Lifetime of `init --from-store` | Ships in 1.0.0, removed in 1.1 |
| D11 | HP-39, HP-40 and the open v0.1.1 notes | RULED: stash or leave. Left as they are (HP-39 in triage, HP-40 blocked, the v0.1.1 notes DOC unreleased); no work on them. The v0.1 line stays installed until all four projects migrate |
| D12 | PRD swap | DOC3 stays the project's PRD until approval; then this becomes kind `prd` and DOC3 is superseded |
| D13 | A fixed AGENTS.md block that explains the docs and the RFAS files | OWNER DIRECTION 2026-11-30: yes, and `init` provides it. One template, one managed block per repo, verified by `check`; `init` writes or refreshes only the block between its markers (the owner running `init` is the approval; `--dry-run` previews, `--no-agents-md` skips); the technical lead drafts the text (HP-42), the PM reviews it |
| D14 | Runtime of the CLI | RULED (owner, 2026-11-30, round 6): a standalone, installable Go CLI named `david` (public repo https://github.com/algoboy-kevin/go-david, MIT), the core of everything; the Hermes plugin becomes UI only and calls `david ... --json`; creation is `david new` (scaffold only, other edits stay file edits). The PRD for the CLI is now docs/PRD.md in that repo; this document remains the plugin project's record. Not ruled: kanban input (PM default: generic cards JSON, optional adapter), where the legacy-store migration lives (PM default: a one-time converter in the plugin repo) |
| D15 | Where state lives | RULED (owner, 2026-11-30, round 6): "for type document like RFAS it should follow a strict format especially state. Only summary and the body itself that are loose. So states are managed inside the YAML document per item." States are STORED per item in strict YAML and gated by `check`; this SUPERSEDES section 7 above (derived statuses never written) and HP-42 section 4; derived values become proposals and mismatch reports |

## 18. Provenance {#provenance}

- Owner direction, 2026-11-30, in the design chat: files in the repo as the source of truth, YAML for requirements,
  specs and features with Markdown for documents, one file per item, a viewer-only plugin, "just like VS Code", and a
  CLI limited to initialisation, check, validation, RFAS sync and display.
- Read: [DOC3] (the v0.1 PRD), [S1] to [S6], [DOC4], [DOC5], the plugin source line counts, `hermes product list`
  counts per project, and the file count of `~/.hermes/product`.
- Owner rulings, 2026-11-30, second round: D1 nested criteria in the requirement's file; D2 and D3 keep every
  current capability that helps the PM understand the situation; D8 yes, migrate documents back into the
  repositories once v1.0.0 is ready; D11 leave HP-39, HP-40 and v0.1.1 as they are. Next: a technical lead designs
  the architecture and mechanics (card HP-42, design only).
- Owner direction, 2026-11-30, third round: "we need to design a fixed AGENTS.md that explain how its work so even
  without parent suplementation, it know how to naviage the DOCS and RFAS" (D13).
- Owner direction, 2026-11-30, round 5: "i'm planing to move the cli into a standalone golang cli that can be
  installed. So it is not hermes plugin constraint" (D14, pending ruling).
- Web search, 2026-11-30 (section 15). Nothing was fetched beyond search snippets.
- Written by the parent as PM. Not reviewed by a second model. Counts are as of 2026-11-30 and are re-derived, not
  carried, when the requirements are recorded.

## Notes

kanban card HP-41 (t_2d1224ba); repo copy docs/supporting/DOC8-v1.0.0-prd.md; owner direction 2026-11-30
