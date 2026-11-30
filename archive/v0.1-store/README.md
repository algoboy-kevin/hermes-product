# v0.1 store — plain-text export (history, not truth)

This directory is the plain-text export of the **v0.1 SQLite product store** for the
`hermes-product` project, taken on **2026-11-30**. It is an archive so the old data stays
legible after the store was frozen.

**This is history, not truth.** The product's truth is `docs/` (the `david` v1.0.0 items:
requirements, criteria, features, specs, reviews, supporting documents) together with
`.david/` (the workspace config and schemas). `docs/` + `.david/` replaced the store. Do not
read anything here as the current state of a requirement, criterion or document. For the
current state, run `david status`, `david show <REF>` or `david check`.

## What is here

| file | contents (as exported) |
|---|---|
| `project.yaml` | the project row and the id counters at export time |
| `requirements.yaml` | 25 requirements (`R1`–`R25`) |
| `criteria.yaml` | 44 acceptance criteria, each with its recorded evidence string |
| `features.yaml` | 14 features (`F#`) |
| `specs.yaml` | 7 specs (`S#`) |
| `docs.yaml` | 8 documents, with `body:` pointing into `docs/` |
| `docs/` | the 8 document bodies (`DOC1`–`DOC8`), plain Markdown |
| `links.yaml` | 153 links across feature/requirement, spec/requirement, feature/spec, feature dependency and doc/external-link kinds |
| `history.yaml` | 252 change-log rows (requirement, criterion, feature, doc, spec) |

Statuses as recorded in the store: all 25 requirements `done`, all 44 criteria `passed`,
all 14 features `shipped`, all 7 specs `implemented`. Those values were written by the v0.1
store and carry the store's evidence model, which `david` does not share. Treat them as the
old record, not as a verified claim. Known problems with that record are in
`docs/reviews/REV1-owner-acceptance-desktop-page.md`.

`archive/v0.1-docs/` (a sibling directory) is an older, separate Markdown snapshot. It is not
part of this export.

## Where the store file is

The store itself is `~/.hermes/product/product.db`. Nothing in the v1.0.0 model writes to it; legacy write paths are removed under HP-49.
Legacy v0.1 modules still name it and some still read it until HP-49 removes them (see DOC11). Do not
migrate it, do not write to it, and do not copy it back into the repository.

## Regenerate this export

The export reads the store and does not change it. Run it from the repository root:

```sh
hermes product export --project hermes-product --out <tmpdir>
```

Then copy the output into this directory. The command takes an `--out` directory with no
default, so give it a fresh one. The export writes only to that directory.
