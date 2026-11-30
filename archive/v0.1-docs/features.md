> **Archived v0.1 aggregate. Do not edit.** Replaced in v1.0.0 by docs/features/F<n>-*.md; the item files under `docs/` are the truth.
> Kept only for history; nothing here is managed by david.

# Features

Header: `layer | needs | requirements`. A feature cannot be `in_progress` while a mandatory dependency is `planned` ([S2](specs/S2-status-and-lint.md)).

| ID | Title | Layer | Status | Needs | Requirements |
|---|---|---|---|---|---|
| F1 | Projects and store | foundation | planned | - | R1 |
| F2 | Entities and validation | foundation | planned | F1 | R2,R4,R5 |
| F3 | Links and feature graph | core | planned | F2 | R3,R9 |
| F4 | Trace, next, lint and PRD scan | core | planned | F3 | R6,R7,R8,R11 |
| F5 | Supporting documents | core | planned | F2 | R10 |
| F6 | Text export and import | foundation | planned | F2 | R13 |
| F7 | External links (kanban) | core | planned | F3 | R12 |
| F8 | Agent guidance | core | planned | F4 | R14 |
| F9 | Code references and coverage | growth | planned | F3 | R15 |
| F10 | Markdown documents (this repo) | foundation | in_progress | - | R16 |
| F11 | Desktop page | growth | planned | F3,F5 | R17,R18 |

## Dependency graph

```mermaid
graph LR
  F1["F1 Projects and store"]
  F2["F2 Entities and validation"]
  F3["F3 Links and feature graph"]
  F4["F4 Trace, next, lint and PRD scan"]
  F5["F5 Supporting documents"]
  F6["F6 Text export and import"]
  F7["F7 External links (kanban)"]
  F8["F8 Agent guidance"]
  F9["F9 Code references and coverage"]
  F10["F10 Markdown documents (this repo)"]
  F11["F11 Desktop page"]
  F1 --> F2
  F2 --> F3
  F3 --> F4
  F2 --> F5
  F2 --> F6
  F3 --> F7
  F4 --> F8
  F3 --> F9
  F3 --> F11
  F5 --> F11
```

Critical path (longest mandatory chain): F1 -> F2 -> F3 -> F4 -> F8.
