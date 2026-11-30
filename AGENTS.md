# AGENTS.md

Instructions for AI coding agents working in this repository. The full rules are in
[CONTRIBUTING.md](CONTRIBUTING.md); this file is the short version. The product narrative is
[docs/PRD.md](docs/PRD.md), the architecture is [docs/supporting/DOC10-architecture.md](docs/supporting/DOC10-architecture.md).

## What this repository is

`hermes-product` is a Hermes **desktop page** that renders a project's product model — requirements,
features, specs, documents, reviews — which [`david`](https://github.com/algoboy-kevin/go-david) owns
as files in the repository (`docs/` items + `.david/` config, schemas and guides).

**This plugin is a UI for a person. It is not an agent tool surface.** The terminal surface is
`david` itself. The plugin ships no CLI verbs and registers no tools — the five tools still listed in
`plugin.yaml`'s `provides_tools` and `cli.py` are being removed (HP-49); do not add to them. If a change would give an agent
a new way to read or write product facts, it belongs in `david`, not here.

Two consequences that are easy to get wrong:

- **The plugin owns no product truth.** It calls `david <verb> --json` and renders the answer. It
  holds no state between reads, caches nothing as truth, and writes nothing back to `docs/`.
- **Never restate a requirement.** "Shall" statements live in `docs/requirements/*.yaml`, one place
  each. A copy in a README, a comment, a test name or this file is drift that `david check` cannot
  see and a human will not notice.

## Where to look first

- `docs/PRD.md` — what the product is and refuses to be (section 3 is the boundary table).
- `docs/supporting/DOC10-architecture.md` — process and data flow, the `--json` contract, failure modes.
- `CONTRIBUTING.md` — branches, the card loop, gates, code conventions.
- `.david/config.yaml` — `docs_root` and `release_branch`; `.david/guides/` — the managed workflow guides.

## Workflow rules (short)

- `main` holds released state, `development` is the integration branch, `wave/<N>-<slug>` is one
  wave, `hp/HP-<n>-<slug>` is one card. **Every change reaches `main` or `development` through a
  pull request** — branch protection requires `pytest` and `ui (node)` to pass.
- One card = one PR into the wave branch, with the card's write roots only. No adjacent cleanups;
  note them in the report.
- Commit and PR title: `type(scope): summary (HP-<n>)`.
- Do not commit or push unless your card says you may; the parent reviews and merges.

## Gates before you open a PR

```
david validate          # 0 problems
david check             # 0 errors
make test-ui            # node --test tests/ui + the render smoke
python3 -m pytest tests -q     # CI runs this; run it locally only when you are alone in the tree
```

A failing gate is a finding to report, never an assertion to loosen.

<!-- david:begin template=1 sha256=b3ff0dd027ae0dde -->
# Working in this repository with david

This text is managed by `david`: `init` refreshes everything between its
markers. Your task card is the authority for which files you may change.

## What is where

Product files live under the docs root named in `.david/config.yaml` — read
that file first (`docs_root` defaults to `docs`). One item is one file whose
name starts with its ID: `R` requirements, `F` features, `S` specs, `REV`
reviews, `DOC` supporting documents. IDs are a kind letter and a number, such
as `R12`; a child is `R12.1`. The config also names active card statuses,
approval gates and phases. Schemas are in `.david/schema/`.

## Read the files, not your memory

`ls`, `grep` and `cat` are enough: `grep -R '^id: R12' docs`, then `cat` the
file. Read the requirement's statements and criteria; read a feature's needs
and criteria. Evidence is quoted text plus `file:line` at a named revision —
the word `passed` alone is never evidence. Shortcuts such as `david show R12`,
`list`, `graph`, `trace` and `check` are optional; the files are the truth.

## The loop: validate, check, decide

1. `david validate` — fix the field and fix named in each error, then re-run.
2. `david check` — resolve broken references, duplicate IDs, cycles and
   state gates. A pending high-severity review blocks the items it names.
3. Decide what is unblocked from `david next` and the rules in the docs.
   Work one card. By default edit no product file unless the card names it.
4. Re-run `validate` and `check`. Never write a state such as `verified`
   without its evidence, and never rewrite a state silently.

## When to stop

If docs and code disagree, a card is ambiguous, a choice is irreversible or
outside your write roots, or a review item is pending: stop and raise a
review item instead of choosing. Do not invent evidence, loosen an assertion
or skip a gate to get green. Do not create plan, progress or report files;
report in the card or your final message.

For depth, read `.david/guides/items.md`, `reviews.md` and `workflow.md`.
<!-- david:end -->
