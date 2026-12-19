---
id: "CAM2"
title: "Enforce consistent visibility between views"
milestone: "M1"
size: "M"
depends_on: ["CAM1", "NET3"]
design: "../design/03-camera.md"
acceptance_criteria: ["[CI] In paired left and right blind-corner fixtures, shoulder switching never reveals a hidden opponent or changes the authoritative result for identical inputs."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Enforce consistent visibility between views

[Design and constraints](../design/03-camera.md) · M1 · Size M

**Prerequisites** · [CAM1](CAM1.md), [NET3](NET3.md)

## Verification

[CI] In paired left and right blind-corner fixtures, shoulder switching never reveals a hidden opponent or changes the authoritative result for identical inputs.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
