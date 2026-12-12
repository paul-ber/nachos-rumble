---
id: "VOX3"
title: "Audition licensed stock performances"
milestone: "M2"
size: "S"
depends_on: ["VOX2", "AUDIO1"]
design: "../design/07-voice.md"
acceptance_criteria: ["[local] Compare two authorized takes per situation at matched loudness in quiet and busy mixes. Record accent, clarity and timing feedback. Import only owner-approved takes with documented rights."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Audition licensed stock performances

[Design and constraints](../design/07-voice.md) · M2 · Size S

**Prerequisites** · [VOX2](VOX2.md), [AUDIO1](AUDIO1.md)

## Verification

[local] Compare two authorized takes per situation at matched loudness in quiet and busy mixes. Record accent, clarity and timing feedback. Import only owner-approved takes with documented rights.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
