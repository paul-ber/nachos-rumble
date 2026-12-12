---
id: "ITEM6"
title: "Author the four party definitions"
milestone: "M1"
size: "M"
depends_on: ["ITEM3", "ART2"]
design: "../design/04-arsenal.md"
acceptance_criteria: ["[local] Salsa, Piñata, Lime and Soda all have distinct effects. Verify expiry, round cleanup and readability from both views."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Author the four party definitions

[Design and constraints](../design/04-arsenal.md) · M1 · Size M

**Prerequisites** · [ITEM3](ITEM3.md), [ART2](ART2.md)

## Verification

[local] Salsa, Piñata, Lime and Soda all have distinct effects. Verify expiry, round cleanup and readability from both views.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
