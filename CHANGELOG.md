# Changelog

## v1.0.1 — UNRELEASED

Patch increment on `v1.0.0` (tag `v1.0.0`, commit `9a81149`). Fixes only in behaviour: the
add-workspace control was built but unreachable. Feature **F15** records the control's scope; it
adds no capability beyond what v1.0.0 claimed. This section is opened before the work lands.
No version bump, merge or tag has been made — those are owner-visible and wait for the cut.

### Fixes

- **Planned, not landed — HP-56:** the workspace folder control existed only inside the
  zero-workspace empty state (`desktop/plugin.js` `NoWorkspaceState`), so with any discovered
  workspace the switcher offered no way to open a repository outside the search roots. The fix
  surfaces the same read-only folder control in the header/menu with three inputs — id,
  display name and path/URL (folder-picker icon) — and explicit loading and fail states.
  Card: HP-56 (`product: F15 R26`, flips R26.1–R26.4). Commit: see `git log --grep=HP-56` on `main`.

### In scope not yet landed

- HP-56 — open a workspace by path while other workspaces exist. The Fixes line above is the
  authoritative record once the change lands; this section is cleared at the cut.

### Known issues at cut

Not cut yet. Carried forward from v1.0.0 until the cut rewrites this section:

- The current PRD is a `david` singleton (`docs/PRD.md`, `id: DOC9`) and is not indexed as a card;
  `david show DOC9` returns `unresolved_ref`. The only `is_prd` card is the superseded DOC3.
- The Acceptance deck has no rows: criteria are nested in requirement YAML and `david list --json`
  returns no criterion items. This is outside the v1.0.1 scope.
- Fourteen criteria on R17, R18, R20 and R25 are `waived` on REV1; 30 are `not_run`.
- `AGENTS.md` is frozen; lines 14–16 still describe the removed tool surface and await owner
  approval for a correction.

### Notes

- Branch shape follows `product-patching`: cut `release/v1.0` from tag `v1.0.0`, land the fix there,
  tag `v1.0.1` on that commit, then merge forward into `development`. That branch rule is unproven
  and awaits owner confirmation before any git action.
- Release notes for a david repo are this `CHANGELOG.md` section only; no `release_notes` DOC is
  created alongside it.
- Requirement R26 (`docs/requirements/R26-open-a-workspace-from-the-page.yaml`, phase `v1.0.1`)
  records the acceptance this patch flips. No `plugin.yaml` version bump until the cut.

## v1.0.0 — 2026-11-30

**Pivot: `david` is the backend.** The product model is files in the repository (`docs/`, with
`.david/` config and schemas), validated and read by `david`. This plugin renders that model on the
desktop page only — the terminal surface is `david` itself, the plugin ships no CLI verbs — and it
owns no product truth and writes nothing back.
Rationale: `docs/PRD.md` (store-first measurements and the boundary table).

**What a reader gets:** one desktop page over david — no store, no tools, no CLI. The page reads
`david --json` at request time and shows the command that changes a thing; it never executes a
write. Release notes are in [DOC12](docs/supporting/DOC12-v1.0.0-release-notes.md).

- **Corpus ported** to `david` item files: 25 requirements (R17, R18, R20 and R25 live; 21 retired
  with recorded reasons), 14 features (F11 shipped, 13 cut with recorded reasons), 7 specs (all
  implemented), 10 supporting documents (9 current, 1 superseded; the PRD is a `david` singleton),
  and one review (REV1, approved). No item was deleted; retired items keep their reason. Of the 44
  acceptance criteria, 14 are `waived` on REV1 and 30 are `not_run`.
- **Page reads `david`'s model**, not the store: `david_client.py` is the subprocess seam and the
  read-only GET routes render its `--json` answers (HP-48). Newer envelopes and workspace schemas
  are refused loudly; failures carry david's `code`, `message` and `fix`. The page holds nothing
  between reads and shows commands instead of running writes.
- **Workspace discovery (HP-54):** the page finds `.david/config.yaml` workspaces by default and
  offers a read-only folder picker for one outside the search path; the remembered path is a
  pointer, not product knowledge.
- **Store frozen.** `~/.hermes/product/product.db` is history: nothing writes to it, nothing
  migrates it, and no runtime path reads product truth from it. The archive is described in
  [DOC11](docs/supporting/DOC11-v0.1-store-archive.md).
- **Shipped skill rewritten** (`skills/using-product`) to teach `david` status / next / check /
  list / show / trace, not the plugin's store.
- **README rewritten** for the david-backed plugin; install and run commands are the Makefile
  targets (`make test`, `make test-ui`, `make doctor`, `make validate`, `make sync`, `make enable`).
- **Store-era corpus retired (HP-55):** R1–R16 and R19/R21/R22/R23/R24 are dropped (21) and
  F1–F10 and F12–F14 are cut (13), each with a `state_reason` naming the ruling; S1–S6 are kept with
  a note that no successor spec exists. The PRD's requirement table now carries a State column.
- **Agent tool surface removed (HP-49):** the plugin ships no CLI verbs and registers no tools
  (`plugin.yaml` declares `provides_tools: []`) and no hooks (`provides_hooks: []`). This plugin is
  a UI for a person, not an agent tool surface.

### Known limitations

- The PRD is a `david` singleton and cannot be cited by id (`david show DOC9` returns
  `unresolved_ref`).
- Fourteen criteria on R17, R18, R20 and R25 are `waived`, not machine-passed, on the owner's
  2026-11-25 acceptance (`docs/reviews/REV1-owner-acceptance-desktop-page.md`). The five criteria
  R19.1, R21.1, R22.1, R23.1 and R24.1 are **not** waived: their requirements are `dropped` and the
  criteria are `not_run` with no evidence, because HP-49 deleted the capabilities they proved
  (DOC10 §2). No real desktop window was driven during this build; visual acceptance is the
  owner's run.
- The managed AGENTS.md block is present (HP-53); `david check` reports no `agents_block_missing`
  warning. `AGENTS.md` is frozen by the owner: it was not edited and `david init` was not run.

### Verification at the cut

`david validate`: 60 files, 0 problems · `david check`: 0 errors, 0 warnings · `make test`: 71
passed on the base commit, but 1 failed / 70 passed after the version bump — see DOC12 §3 for the
out-of-root cause · `make test-ui`: 74 node checks plus 221 render checks, 0 failures ·
`make doctor`: 0 tools, 0 hooks · `make validate`: Validation passed. Full output is quoted in DOC12 §3.

## v0.1.0 — 2026-11-25

First tagged release of the store-first `product` plugin (tag `v0.1.0`, commit `82ddc55`).
Reconstructed from `docs/supporting/DOC6-hermes-product-v0-1.md`.

- Document kinds `release_notes` and `run_log`; Docs deck kind filter (R19, R20).
- Single desktop page: project switcher, six focus views, state tabs, card views, feature
  graph toggle (F11, R17, R18).
- Kind badge on every document card (R25).
- `origin` field (owner | derived | import) on requirements, features and specs (F12, R21).
- Lint checks `card_without_ref` and `completed_without_review` (F13, R22, R23).
- `list` and `next` accept `--phase` to scope a release (F14, R24).
- Fix: `--kind` help text lists the new document kinds (HP-29); badge label lower case (HP-38);
  `/info` version test reads `plugin.yaml` (HP-37).
