---
id: S3
title: "Text export and import"
summary: "Goal: the whole project as plain text that diffs cleanly in git, and a lossless way back."
state: implemented
requirements: ["R13"]
needs: []
paths: []
blocked: false
body: ""
---

# S3 Text export and import

> **Retired in v1.0.0 (HP-49).** This spec describes the v0.1 store data model, which was deleted. No successor spec exists to name in `superseded_by`: the model is owned by david's `.david/schema/` and the split is recorded in [DOC10](../supporting/DOC10-architecture.md) §2. The state stays `implemented` because the schema allows no honest successor without a target. Kept as the record of what v0.1 did.

`draft | requirements R13 | features F6`

Goal: the whole project as plain text that diffs cleanly in git, and a lossless way back.

## Layout of an export

```
<project-slug>/
  project.yaml            slug, name, root
  requirements.yaml       list of R# with fields and links
  criteria.yaml           list of A#
  features.yaml           list of F# with edges
  specs.yaml              list of S#
  docs.yaml               list of DOC# (metadata and summary)
  links.yaml              all link-table rows, sorted
  history.yaml            the log, oldest first
  docs/                   one markdown file per DOC body: DOC<id>-<slug>.md
```

## Rules

- IDs, fields and links are written in a fixed order (by ID, then field order of [S1](S1-data-model.md)), so two exports of an unchanged store are identical.
- `updated_at` is exported; export time is not.
- Import into an empty store reproduces the store exactly. Import into a non-empty store merges by ID, reports conflicts and never overwrites an existing entry.
- A DOC with `body_ref` exports the reference and hash only, not the external file.
- An R#, F# or S# `body` (schema v2, S1 section 3.1) is a `body` key in that entry's own YAML row, written as a literal block, and is omitted when empty. An export without `body` keys still imports (NULL); a body that is not text is rejected naming file and entry; on a merge into an existing project a differing body is a conflict like any other field.
- The export is the copy that is committed to git, next to the PRD. The SQLite file is a cache that can be rebuilt from it.
