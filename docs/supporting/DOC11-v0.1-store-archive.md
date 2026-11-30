---
id: DOC11
title: "v0.1 store archive"
kind: design
summary: "What the frozen v0.1 SQLite store held, the counts in its plain-text export, where the archive lives, and the rule that no runtime path reads the store."
state: current
links: []
body: ""
---

# v0.1 store archive

## What the store was {#what}

Through v0.1 the product's knowledge lived in one SQLite database at `~/.hermes/product/product.db`,
shared by every project on the machine. It held the requirements, their acceptance criteria, the
features, the specs, the links between them, the document records and bodies, and a change-log of
every state move. The store was the only source of product truth until v1.0.0 (DOC8, DOC9).

v1.0.0 replaced it. `docs/` and `.david/` are now the truth, read through `david`. The store is
frozen: nothing writes to it, and it is not migrated. This document explains what it held so the
archive stays legible.

## What it held, counted {#counts}

The counts come from the plain-text export of the store, taken on 2026-11-30 with
`hermes product export --project hermes-product --out <tmpdir>`. The export was copied into
`archive/v0.1-store/`, and the counts were taken from those files:

| what | count | where it was counted |
|---|---|---|
| requirements | 25 (`R1`–`R25`), all `status: done` | `requirements.yaml`, one top-level entry per requirement |
| acceptance criteria | 44, all `status: passed` | `criteria.yaml`, one top-level entry each |
| features | 14, all `status: shipped` | `features.yaml` |
| specs | 7, all `status: implemented` | `specs.yaml` |
| documents | 8 (`DOC1`–`DOC8`) | `docs.yaml`, and `docs/` holds the 8 bodies |
| links | 153: 25 feature-requirement, 31 spec-requirement, 16 feature-spec, 10 feature-dependency, 28 doc, 43 external | `links.yaml`, counted per key |
| change-log rows | 252: 109 requirement, 52 criterion, 38 feature, 32 doc, 21 spec | `history.yaml`, counted by `entity_type` |

The export command reported the same entity totals (25, 44, 14, 7, 8). The counts above are the
totals in the files, not a separate query against the store.

Those statuses are the store's own record. They are not an audit. Fourteen criteria of R17, R18, R20
and R25 were recorded as `passed` on prose evidence, which `david` cannot resolve. They are restated
as `waived` in `docs/reviews/REV1-owner-acceptance-desktop-page.md`.

## Where the archive lives {#where}

- Export: `archive/v0.1-store/` (the YAML files and `docs/`). `archive/v0.1-store/README.md` says what
  it is, that it is history rather than truth, and how to regenerate it.
- Store file: `~/.hermes/product/product.db`. It is kept on the machine, not in git (`*.db` is
  ignored). Backups from the store's life sit beside it.

## The rule: nothing new reads the store {#rule}

The v1.0.0 runtime does not read `product.db`. The rule is that nothing may. The proof command is:

```sh
grep -rn "product.db" --include=*.py . | grep -v tests/ | grep -v archive/
```

This is not yet a clean result. The legacy v0.1 modules still name the store (`store.py`, `cli.py`,
`dashboard/plugin_api.py`), and the dashboard API opens it read-only. Those modules are removed under
HP-49. Until then they are legacy: nothing is added to them, and no new code may read the store.
