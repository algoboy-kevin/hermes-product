# hermes-product

A Hermes desktop page that renders a project's product model — requirements, features, specs,
documents. The model is owned by [`david`](#where-truth-lives): a set of Markdown and YAML files in
the repository, read and checked by one Go CLI. The terminal surface is `david` itself; this plugin
ships no CLI verbs of its own. This plugin is a viewer: it owns no product truth and writes nothing
back.

**This plugin is a UI for a person. It is not an agent tool surface.** It ships no CLI verbs and
registers no tools (`plugin.yaml` declares `provides_tools: []`); HP-49 removed the five old tools.
An agent reads the same facts with `david status`, `david list`, `david show`, `david trace`,
`david next` and `david check`.

## Why it works this way

The store-first model (entries in `~/.hermes/product/product.db`, bodies held beside them) was
measured and dropped. Given only a repository, an agent located the product documents in 2 of 4
fresh runs. Bringing one ordinary repository into the store took about 300 CLI process starts
and twelve minutes, almost all of it start-up. Store-hosted bodies also produced links that
only resolved on one checkout. `david` answers those findings: the model is files in the repo,
state is written in place, and `david` validates and reads them. The store is frozen history.

## Install and run

Run these from a checkout of this repository.

```bash
make test          # pytest suite (uv fallback if deps are missing)
make test-ui       # desktop page tests under node:test, no npm, no build step
make doctor        # hermes plugins doctor: manifest and register(ctx)
make validate      # hermes plugins validate: catalog admission checks
make sync          # copy the code (not docs/) to ~/.hermes/plugins/product
make enable        # hermes plugins enable product, for the active profile
make disable       # hermes plugins disable product
```

Use `make sync`, not `make link`. `make link` symlinks the plugin directory, and the desktop
scanner skips symlinked plugin dirs, so the sidebar page will not appear. `make link` and
`make unlink` are for the CLI and tools only. After `make sync`, restart or rescan the desktop
app to materialise the page.

## What the page shows

- **Deck by kind**: requirements, acceptance, features, specs and documents, each as a deck of
  cards.
- **State tabs**: All, then one tab per workflow state with its count.
- **Docs kind filter**: after the state tabs, defaulting to All.
- **Feature graph**: a Cards | Graph toggle on Features only, drawn from the dependency graph.
- **PRD landing**: a project opens on its PRD, rendered as Markdown.

The page reads `david`'s `--json` answers through `david_client.py` and the read-only GET routes.
It holds nothing between reads and shows the command that changes a thing; it never runs a write.

## Where truth lives

- The product model is in `docs/`: one item per file (`docs/requirements/`, `docs/features/`,
  `docs/specs/`, `docs/reviews/`, `docs/supporting/`, and the PRD at `docs/PRD.md`).
- `.david/` holds the workspace config and the schemas that item files are checked against.
- `david` reads both. Start with `david status`, `david next` and `david check`.
- `~/.hermes/product/product.db` is frozen history. Nothing should write to it or read product
  truth from it.
- R1–R16 are retired in v1.0.0: the store-era capabilities they state were deleted and are owned
  by `david` ([DOC10 §2](docs/supporting/DOC10-architecture.md)). F1–F10 are cut for the same
  ruling. The retired rows in the PRD record what v0.1 did, not what this plugin does now.

## Known limits

- The PRD is a `david` singleton. It cannot be cited by id; `david show DOC9` returns
  `unresolved_ref` (the id in its front matter is not addressable).
- Fourteen criteria on R17, R18, R20 and R25 are `waived` on the owner's 2026-11-25
  acceptance (`docs/reviews/REV1-owner-acceptance-desktop-page.md`), not machine-checked.
- The managed AGENTS.md block is present (HP-53); `david check` reports no `agents_block_missing`
  warning. `david init` owns that block; this plugin does not write it.

## License

MIT
