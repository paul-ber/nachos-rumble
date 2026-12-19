---
id: "CAM1"
title: "Switch and collide the two camera rigs"
milestone: "M1"
size: "M"
depends_on: ["MOVE1"]
design: "../design/03-camera.md"
acceptance_criteria: ["[CI] Switch 100 times while moving through a narrow doorway. No extra movement, interrupted action, clipped near plane or visible local hat in first person."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Switch and collide the two camera rigs

[Design and constraints](../design/03-camera.md) · M1 · Size M

**Prerequisites** · [MOVE1](MOVE1.md)

## Verification

[CI] Switch 100 times while moving through a narrow doorway. No extra movement, interrupted action, clipped near plane or visible local hat in first person.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
