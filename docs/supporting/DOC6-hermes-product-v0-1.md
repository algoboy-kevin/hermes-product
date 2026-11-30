---
id: DOC6
title: "hermes-product v0.1"
kind: release_notes
summary: "Open release notes for the next hermes-product version: features by F# and commit, fixes by card key and commit; frozen at the cut."
state: current
links: []
body: ""
---

# hermes-product v0.1

**Version 0.1.0 · tag `v0.1.0` on `main` · commit `82ddc55` · cut 2026-11-25.**
First tagged release of the `product` plugin. Target phase `v0.1`; store schema at cut: v6.

Frozen at the cut: later fixes appear on their cards, never as edits to this document.

## Features (F# + commit)

- **F5 / R19** — document kinds `release_notes` and `run_log`; the Docs deck gained a kind
  filter after the state tabs. Commit `6f916a6` (card HP-29).
- **F11 / R17 + R18** — the single desktop page: project switcher with a New project
  dialog, six focus views that land on the rendered PRD, status tabs with counts, card
  views for requirements / acceptance / specs / docs, and cards-or-graph for features.
  Commits `c53fb51` (HP-14 Lane B), `cba79d9`, `8e003de`, `3ad57d9` (two-pane document
  reader), `bf31ba3` (pin + PRD-first ordering).
- **F11 / R20** — kind filter on the Docs deck. Commit `6f916a6` (card HP-29).
- **F11 / R25** — a kind badge on every document card: the same pill as the state chip,
  one colour per kind, the PRD badge unchanged. Commits `f734b1c` (card HP-38) and
  `8771eba` (owner's lower-case label tweak). Contract: S7.
- **F12 / R21** — `origin` field (owner | derived | import) on requirements, features and
  specs, `list --origin`, schema v6 with backfill. Commit `fb4e67e` (card HP-33).
- **F13 / R22 + R23** — lint checks `card_without_ref` (a ready card that cites nothing)
  and `completed_without_review` (a card completed after the rule date with no review
  step) over the boards a project is linked to. Commit `28e02c0` (card HP-35).
- **F14 / R24** — `list [R|F] --phase vX` and `next --phase vX`: a release's scope is one
  command. Commit `0bd96a3` (card HP-36).

## Fixes (card key + commit)

- **HP-29** — `--kind` help text lists the new document kinds. Commit `6f916a6`.
- **HP-38** — the badge label reads lower case (`release notes`, not `RELEASE NOTES`), on
  the owner's instruction. Commit `8771eba`.
- **HP-37** — the `/info` version test pinned the literal `0.0.1`; it now reads
  `plugin.yaml`, so a version bump cannot break the suite again. Commit `82ddc55`.

## In scope, not yet landed

None. Every v0.1 requirement and feature is `done` / `shipped` at the cut.

## Known issues at cut

None. No bug card carries the label `affects: v0.1`.

Residual, recorded rather than hidden: 33 of the 44 passed acceptance criteria carry free
text evidence rather than a quoted `path:line` (see `hermes product verify --rev v0.1.0`).

## Verification at the cut

- `hermes product verify --rev v0.1.0` → 44 passed criteria, 11 ok, 0 drift, 0 fail.
- `hermes product lint --project hermes-product` → 0 errors, 0 warnings.
- `make test` → 1064 passed · `make test-ui` → 237 checks, 0 failures.
- Owner acceptance of the page (card HP-34): A26–A33, A35–A38 and A43–A44 pass with the
  owner's verdict recorded against them, evidence level `staging` (checked in the running
  desktop app, not in a release build).

## Notes

- Tag: on `main` (hermes-product has no `development` branch; the baseline exception does
  not apply).
- Store migration: the live store was v5; the first CLI open on the 0.1.0 build migrated
  it to v6 with an automatic backup (`product.db.bak-v5`), row counts unchanged.
- Baseline export: `~/Documents/Github/product-baseline`, tag
  `baseline-2026-11-25-v0.1.0`.
