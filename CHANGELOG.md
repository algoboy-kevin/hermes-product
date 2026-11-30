# Changelog

## Unreleased — v1.0.0

**Pivot: `david` is the backend.** The product model is files in the repository (`docs/`, with
`.david/` config and schemas), validated and read by `david`. This plugin renders that model on the
desktop page only — the terminal surface is `david` itself, the plugin ships no CLI verbs — and it
owns no product truth and writes nothing back.
Rationale: `docs/PRD.md` (store-first measurements and the boundary table).

- **Corpus ported** to `david` item files: 25 requirements (R), 14 features (F), 7 specs (S),
  8 documents (DOC), and one review (REV1). No item was deleted; retired items keep their reason.
- **Page reads `david`'s model**, not the store: `david_client.py` is the subprocess seam and the
  read-only GET routes render its `--json` answers (HP-48). The page holds nothing between reads
  and shows commands instead of running writes.
- **Store frozen.** `~/.hermes/product/product.db` is history: nothing writes to it, nothing
  migrates it, and no runtime path reads product truth from it.
- **Shipped skill rewritten** (`skills/using-product`) to teach `david` status / next / check /
  list / show / trace, not the plugin's store.
- **README rewritten** for the david-backed plugin; install and run commands are the Makefile
  targets (`make test`, `make test-ui`, `make doctor`, `make validate`, `make sync`, `make enable`).
- **Store-era corpus retired (HP-55):** R1–R16 dropped and F1–F10 cut with reasons naming the
  HP-49 ruling. S1–S6 are kept with a note that no successor spec exists. The PRD's requirement
  table now carries a State column.
- **Agent tool surface removed (HP-49):** the plugin ships no CLI verbs and registers no tools
  (`plugin.yaml` declares `provides_tools: []`). This plugin is a UI for a person, not an agent
  tool surface.

### Known limitations

- The PRD is a `david` singleton and cannot be cited by id (`david show DOC9` returns
  `unresolved_ref`).
- Fourteen criteria on R17, R18, R20 and R25 are `waived`, not machine-passed, on the owner's
  2026-11-25 acceptance (`docs/reviews/REV1-owner-acceptance-desktop-page.md`). Five more criteria
  (R19.1, R21.1, R22.1, R23.1, R24.1) are waived on the HP-49 ruling: their only proof was in
  deleted tests (DOC10 §2).
- The managed AGENTS.md block is present (HP-53); `david check` reports no `agents_block_missing`
  warning.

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
