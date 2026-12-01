---
id: F15
title: Workspace onboarding from the page
layer: growth
state: planned
state_reason: Planned for patch v1.0.1; not shipped. Records the add-workspace control owner ruled on 2026-12-01.
needs:
- F11
optional_needs: []
specs: []
requirements:
- R26
paths:
- desktop/plugin.js
- tests/ui/core.test.mjs
- tests/ui/esm-render.mjs
blocked: false
body: ''
---

## Outcome

A user can add a david workspace to the Product page from the page itself, with an explicit id,
display name and local path (or a `file://` URL), without editing configuration.

## Notes

Patch v1.0.1. The read-only GET `/workspaces?path=` already exists (`dashboard/plugin_api.py`);
this feature only makes it reachable while other workspaces are listed. Product truth stays in
`.david/config.yaml`; the three inputs are UI pointers, not a second store.
