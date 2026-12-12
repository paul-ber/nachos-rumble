---
id: "MOVE1"
title: "Implement the capsule step and movement profiles"
milestone: "M1"
size: "M"
depends_on: ["CORE2"]
design: "../design/03-camera.md"
acceptance_criteria: ["[CI] Replay ramps, stairs, low ceilings and ledges at three render rates. Jump buffering expires on the configured tick and final positions agree within 1 cm."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Implement the capsule step and movement profiles

[Design and constraints](../design/03-camera.md) · M1 · Size M

**Prerequisites** · [CORE2](CORE2.md)

## Verification

[CI] Replay ramps, stairs, low ceilings and ledges at three render rates. Jump buffering expires on the configured tick and final positions agree within 1 cm.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
