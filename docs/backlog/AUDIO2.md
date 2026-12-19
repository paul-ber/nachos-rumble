---
id: "AUDIO2"
title: "Mix distance layers and obstruction transitions"
milestone: "M1"
size: "M"
depends_on: ["AUDIO1", "ART3"]
design: "../design/12-audio.md"
acceptance_criteria: ["[local] Record open and obstructed passages at three distances. Verify no clipping, no abrupt cutoff and correct music ducking with mixer meters."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Mix distance layers and obstruction transitions

[Design and constraints](../design/12-audio.md) · M1 · Size M

**Prerequisites** · [AUDIO1](AUDIO1.md), [ART3](ART3.md)

## Verification

[local] Record open and obstructed passages at three distances. Verify no clipping, no abrupt cutoff and correct music ducking with mixer meters.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
