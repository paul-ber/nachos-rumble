---
id: "VOX2"
title: "Review subtitle timing across a match"
milestone: "M1"
size: "S"
depends_on: ["VOX1", "UI4"]
design: "../design/07-voice.md"
acceptance_criteria: ["[playtest] Four players identify the speaker and event for at least five of six cues with audio disabled. No line obscures a draft choice."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Review subtitle timing across a match

[Design and constraints](../design/07-voice.md) · M1 · Size S

**Prerequisites** · [VOX1](VOX1.md), [UI4](UI4.md)

## Verification

[playtest] Four players identify the speaker and event for at least five of six cues with audio disabled. No line obscures a draft choice.

Run the scenario with friends. Attach anonymized notes, build ID, counts and any dissenting feedback. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
