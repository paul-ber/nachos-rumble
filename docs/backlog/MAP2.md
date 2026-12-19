---
id: "MAP2"
title: "Block out Plaza Limón and its spawn graph"
milestone: "M1"
size: "M"
depends_on: ["MAP1", "MODE1", "ART1"]
design: "../design/14-maps.md"
acceptance_criteria: ["[local] Verify at least eight reachable spawn markers, three connected routes, no exposed opposing initial spawns and an owner walkthrough of scale and sightlines."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Block out Plaza Limón and its spawn graph

[Design and constraints](../design/14-maps.md) · M1 · Size M

**Prerequisites** · [MAP1](MAP1.md), [MODE1](MODE1.md), [ART1](ART1.md)

## Verification

[local] Verify at least eight reachable spawn markers, three connected routes, no exposed opposing initial spawns and an owner walkthrough of scale and sightlines.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
