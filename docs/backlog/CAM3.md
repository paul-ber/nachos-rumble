---
id: "CAM3"
title: "Review camera comfort in the plaza"
milestone: "M1"
size: "S"
depends_on: ["CAM2", "MAP2"]
design: "../design/03-camera.md"
acceptance_criteria: ["[playtest] Each tester completes a round in both views, rates control at least 4/5 and reports any accidental view changes, obstruction or unfair visibility."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Review camera comfort in the plaza

[Design and constraints](../design/03-camera.md) · M1 · Size S

**Prerequisites** · [CAM2](CAM2.md), [MAP2](MAP2.md)

## Verification

[playtest] Each tester completes a round in both views, rates control at least 4/5 and reports any accidental view changes, obstruction or unfair visibility.

Run the scenario with friends. Attach anonymized notes, build ID, counts and any dissenting feedback. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
