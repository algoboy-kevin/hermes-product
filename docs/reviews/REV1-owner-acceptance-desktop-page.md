---
id: REV1
title: "Owner acceptance of the desktop page (HP-34), 2026-11-25"
type: decision
severity: low
state: approved
requires_user_approval: true
options: []
recommendation: "Accept the desktop page as delivered; the four requirements below carry `waived` criteria citing the accepted lines."
blocks: []
related: ["R17", "R18", "R20", "R25"]
decision: "Accepted 2026-11-25 by the owner in the running desktop app (card HP-34, 'Its beautiful'). R17/R18/R20/R25 criteria are waived on this decision; no machine check was recorded."
summary: "The v0.1 store recorded R17/R18/R20/R25 criteria as passed on the owner's acceptance alone. david requires evidence to resolve to a repo line, so the acceptance is recorded here as a decision and each criterion cites its line."
body: ""
---

# Owner acceptance of the desktop page (HP-34), 2026-11-25

The v0.1 store recorded 14 criteria of R17, R18, R20 and R25 as `passed` with prose evidence: the
page was driven in the running desktop app on 2026-11-25 and the owner approved it, and the same
behaviours are pinned by `tests/ui/esm-render.mjs` and `tests/ui/core.test.mjs`. Prose is not a
resolvable citation in david, so the acceptance is recorded as this decision and each criterion
cites one of the lines below.

## Accepted

- R17 desktop navigation: owner accepted the page in the running desktop app on 2026-11-25 (card HP-34) and the same behaviours are pinned by tests/ui/esm-render.mjs session A.
- R18 card views by state: owner accepted the card views and status tabs in the running app on 2026-11-25 (card HP-34), pinned by tests/ui/esm-render.mjs session A.
- R20 docs deck kind filter: the kind filter was accepted by the owner in the running app on 2026-11-25 (card HP-34) and is pinned by tests/ui/esm-render.mjs.
- R25 document kind badge: labels, colours and the pill are pinned by tests/ui/core.test.mjs (kindBadge) and tests/ui/esm-render.mjs, and the owner accepted the rendering on 2026-11-25.

## Source record (v0.1 store, verbatim)

- R17.1–R17.5, R18.1–R18.3: owner acceptance 2026-11-25 (card HP-34): the page was driven in the running desktop app and approved ('Its beautiful'); the same behaviours are pinned by tests/ui/esm-render.mjs session A.
- R20.1–R20.4: unit pin: tests/ui/esm-render.mjs (kind filter checks); owner acceptance 2026-11-25 (HP-34) in the running app.
- R25.1: labels/colours/pill pinned by tests/ui/core.test.mjs (kindBadge) and tests/ui/esm-render.mjs (fixture deck: report, release notes, run log); owner accepted the rendering 2026-11-25.
- R25.2: tests/ui/esm-render.mjs asserts zero badges on the requirements, acceptance, features and specs decks and that the pre-existing checks pass unmodified; owner accepted 2026-11-25.

## Consequence

Those 14 criteria are `waived`, not `passed`: accepted by a person, not measured by a machine check
that david can point at. A later release that wants machine proof adds the UI assertion and flips
them to `passed` with a quoted line. Nothing here downgrades the shipped desktop page — the
requirements stay `done` because every criterion is either passed or waived.
