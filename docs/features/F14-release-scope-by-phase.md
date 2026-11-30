---
id: F14
title: Release scope by phase
layer: core
state: cut
state_reason: "retired in v1.0.0: HP-49 deleted the store-era module that carried it; the capability now lives in david (document kinds are free-form, `david check` reports findings, `david list --phase` scopes a release)"
needs: []
optional_needs: []
specs: []
requirements:
- R24
paths: []
blocked: false
body: ''
---

## Outcome

Release scope by phase, as shipped: serves R24.

## Notes

Target phase (store): v0.1.
Description (store): list and next can be filtered by the target release in the phase field, so what is in release vX is one command (HP-36).
