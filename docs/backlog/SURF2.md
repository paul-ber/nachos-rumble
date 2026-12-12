---
id: "SURF2"
title: "Pool sand tracks and dust"
milestone: "M1"
size: "S"
depends_on: ["SURF1", "MAP2"]
design: "../design/06-surfaces.md"
acceptance_criteria: ["[local] Walk 500 steps. Only sand receives tracks, at most 16 remain visible, and no extra network bytes appear during the capture."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Pool sand tracks and dust

[Design and constraints](../design/06-surfaces.md) · M1 · Size S

**Prerequisites** · [SURF1](SURF1.md), [MAP2](MAP2.md)

## Verification

[local] Walk 500 steps. Only sand receives tracks, at most 16 remain visible, and no extra network bytes appear during the capture.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
