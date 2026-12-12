---
id: "QA2"
title: "Check UI screenshots and layout bounds"
milestone: "M1"
size: "S"
depends_on: ["UI3"]
design: "../design/16-verification.md"
acceptance_criteria: ["[CI] Compare all three resolutions and two UI scales. A deliberately clipped label and an out-of-tolerance image both fail with a diff artifact."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Check UI screenshots and layout bounds

[Design and constraints](../design/16-verification.md) · M1 · Size S

**Prerequisites** · [UI3](UI3.md)

## Verification

[CI] Compare all three resolutions and two UI scales. A deliberately clipped label and an out-of-tolerance image both fail with a diff artifact.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
