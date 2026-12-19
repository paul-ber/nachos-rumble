---
id: "MAP3"
title: "Polish plaza landmarks and review traffic"
milestone: "M1"
size: "M"
depends_on: ["MAP2", "CAM2"]
design: "../design/14-maps.md"
acceptance_criteria: ["[playtest] Capture two- and eight-player sessions. Median time to first encounter stays below 15 seconds and fewer than 10% of respawns end in elimination within two seconds. Record owner look review."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Polish plaza landmarks and review traffic

[Design and constraints](../design/14-maps.md) · M1 · Size M

**Prerequisites** · [MAP2](MAP2.md), [CAM2](CAM2.md)

## Verification

[playtest] Capture two- and eight-player sessions. Median time to first encounter stays below 15 seconds and fewer than 10% of respawns end in elimination within two seconds. Record owner look review.

Run the scenario with friends. Attach anonymized notes, build ID, counts and any dissenting feedback. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
