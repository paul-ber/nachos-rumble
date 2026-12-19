---
id: "VOX1"
title: "Choose contextual lines with bounded repetition"
milestone: "M1"
size: "S"
depends_on: ["CORE3", "UI1"]
design: "../design/07-voice.md"
acceptance_criteria: ["[CI] A seeded event burst honors priority, expiry, four-second spacing and the three-line history. Muted dialogue and missing clips still display enabled subtitles."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Choose contextual lines with bounded repetition

[Design and constraints](../design/07-voice.md) · M1 · Size S

**Prerequisites** · [CORE3](CORE3.md), [UI1](UI1.md)

## Verification

[CI] A seeded event burst honors priority, expiry, four-second spacing and the three-line history. Muted dialogue and missing clips still display enabled subtitles.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
