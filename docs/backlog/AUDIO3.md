---
id: "AUDIO3"
title: "Evaluate directional readability"
milestone: "M1"
size: "S"
depends_on: ["AUDIO2", "MAP2"]
design: "../design/12-audio.md"
acceptance_criteria: ["[playtest] At least three of four listeners locate six of eight hidden directional cues on headphones. Record the speaker comparison and missed cues."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Evaluate directional readability

[Design and constraints](../design/12-audio.md) · M1 · Size S

**Prerequisites** · [AUDIO2](AUDIO2.md), [MAP2](MAP2.md)

## Verification

[playtest] At least three of four listeners locate six of eight hidden directional cues on headphones. Record the speaker comparison and missed cues.

Run the scenario with friends. Attach anonymized notes, build ID, counts and any dissenting feedback. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
