---
id: "ITEM3"
title: "Layer local feel and confirmed feedback"
milestone: "M1"
size: "M"
depends_on: ["ITEM2", "ANIM2", "AUDIO1", "SURF1"]
design: "../design/04-arsenal.md"
acceptance_criteria: ["[local] Capture one action in both views for each family. Verify draw, reload, inspect, motion reduction, near and far mixes, surface effects and one marker per confirmed event."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Layer local feel and confirmed feedback

[Design and constraints](../design/04-arsenal.md) · M1 · Size M

**Prerequisites** · [ITEM2](ITEM2.md), [ANIM2](ANIM2.md), [AUDIO1](AUDIO1.md), [SURF1](SURF1.md)

## Verification

[local] Capture one action in both views for each family. Verify draw, reload, inspect, motion reduction, near and far mixes, surface effects and one marker per confirmed event.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
