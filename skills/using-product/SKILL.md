---
name: using-product
description: "Use when reading the repo's david product model in docs/."
---

# Using the product model (david)

A repo's product truth is its `docs/` item files, read and checked by `david`. The
`hermes-product` page only renders what `david` says; do not read product state from the page,
the plugin or `~/.hermes/product/product.db` (frozen history).

Kinds: R# requirements, F# features, S# specs, REV# reviews, DOC# documents, and the PRD at
`docs/PRD.md` (not citable by id). `david` takes no `--project`: run it from the repo root.

R1–R16 and F1–F10 are retired in v1.0.0: those store-era capabilities were deleted by HP-49 and
are owned by `david` (DOC10 §2). Their items remain as the record of v0.1, not as live behaviour.
This plugin registers no agent tools and no CLI verbs; use the `david` verbs below instead.

## Start here

```bash
david status     # counts, progress, reviews, next action, problems
david next       # the one action david would take, why, and what to read
david check     # references, ids, cycles, gates, evidence; 0 errors required
```

`status` first, `next` before picking work, `check` before calling anything done.

## Reading items

```bash
david list [R|F|S|REV|DOC] [--phase P]   # one line per item
david show REF                            # one item's detail
david show REF --body [--section H] [--max-chars N]
david trace REF                           # everything connected to REF
david graph [--critical]                  # feature dependency graph
```

Add `--json` for structure. `list` and `graph` output has no `schema` field; the others
carry `schema: 1`. Read prose with `show REF --body`, bounded by `--section` and `--max-chars`.
Never paste whole bodies into context. A `--section` that matches no heading fails with
`unresolved_section`.

## Changing an item

```bash
david set REF state=VALUE [reason="..."]
```

`set` writes only that item's state line, after the gates pass. A refusal names the file and
the fix, exits 1, and leaves the file untouched. Derived states (a spec's `verified`) are
refused; `david check` decides them. Never hand-edit a state line.

## Cards

A card that works on an item names the item's id in its body. `david sync` reads a cards JSON
file and prints proposed moves without writing; apply an accepted one with `david set`.

## Rules

- Status lives in item files, never in prose or in a card.
- `verified` or `done` only from criteria that are passed, or waived with a cited decision.
- Evidence must resolve to a repo line; `david check --rev GITREV` tests it at a revision.
- The managed `agents_block_missing` warning is gone: the AGENTS.md block is present (HP-53).
  `david init` owns that block; this plugin does not write it.
