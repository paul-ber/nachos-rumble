---
id: "SURF1"
title: "Derive contact audio from distance and surface"
milestone: "M1"
size: "S"
depends_on: ["MOVE1", "AUDIO1"]
design: "../design/06-surfaces.md"
acceptance_criteria: ["[CI] Cross all four materials at two speeds, jump and teleport. Assert exactly the expected contact sequence with no airborne or correction sounds."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Derive contact audio from distance and surface

[Design and constraints](../design/06-surfaces.md) · M1 · Size S

**Prerequisites** · [MOVE1](MOVE1.md), [AUDIO1](AUDIO1.md)

## Verification

[CI] Cross all four materials at two speeds, jump and teleport. Assert exactly the expected contact sequence with no airborne or correction sounds.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
