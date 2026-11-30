---
id: DOC7
title: "hermes-product v0.1.1 (UNRELEASED)"
kind: release_notes
summary: "Patch release for the minor issues the owner found after v0.1.0."
state: current
links: []
body: ""
---

# hermes-product v0.1.1 (UNRELEASED)

Target release `phase v0.1.1`. Open since 2026-11-25, immediately after the v0.1.0 cut.
Patch increment: fixes only, no new capability (product-versioning step 7: minor = features, patch = fixes only).

## Intake open

Awaiting the owner's list of minor issues found after v0.1.0. Each reported issue is captured as
one triage card (`product-issues` funnel) before it becomes a fix; a bug card carries
`affects: v0.1.0` and its fix lands here as card key + commit.

## Fixes (card key + commit)

(filled as the fixes land)

## In scope, not yet landed

(the owner's reported issues, once triaged)

## Known issues at cut

(filled at the cut from bug cards labelled `affects: v0.1.1`)

## Notes

- Cut shape: bump 0.1.0 -> 0.1.1 in `plugin.yaml` + `dashboard/plugin_api.py`, tag `v0.1.1` on `main`,
  `make sync`, re-run lint + verify, freeze this document with the tag sha, export the baseline.
