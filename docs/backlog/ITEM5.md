---
id: "ITEM5"
title: "Author the first eight arcade definitions"
milestone: "M1"
size: "M"
depends_on: ["ITEM3", "ART2"]
design: "../design/04-arsenal.md"
acceptance_criteria: ["[local] Load eight distinct IDs with complete clips, sounds and both view references. Capture one uninterrupted equip and action cycle for each view and each ID."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Author the first eight arcade definitions

[Design and constraints](../design/04-arsenal.md) · M1 · Size M

**Prerequisites** · [ITEM3](ITEM3.md), [ART2](ART2.md)

## Verification

[local] Load eight distinct IDs with complete clips, sounds and both view references. Capture one uninterrupted equip and action cycle for each view and each ID.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
