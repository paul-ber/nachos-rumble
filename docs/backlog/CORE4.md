---
id: "CORE4"
title: "Bake and validate versioned catalogs"
milestone: "M1"
size: "S"
depends_on: ["CORE1"]
design: "../design/01-architecture.md"
acceptance_criteria: ["[CI] Changing authoring order leaves the content hash unchanged. Duplicated stable IDs fail the bake."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Bake and validate versioned catalogs

[Design and constraints](../design/01-architecture.md) · M1 · Size S

**Prerequisites** · [CORE1](CORE1.md)

## Verification

[CI] Changing authoring order leaves the content hash unchanged. Duplicated stable IDs fail the bake.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
