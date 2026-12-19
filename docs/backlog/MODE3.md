---
id: "MODE3"
title: "Compose the six modifier cards"
milestone: "M1"
size: "M"
depends_on: ["MODE2", "MOVE1"]
design: "../design/13-rounds.md"
acceptance_criteria: ["[CI] Test all eight full slot combinations, replacement order and rematch reset. Classic has zero active cards and no draft countdown."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Compose the six modifier cards

[Design and constraints](../design/13-rounds.md) · M1 · Size M

**Prerequisites** · [MODE2](MODE2.md), [MOVE1](MOVE1.md)

## Verification

[CI] Test all eight full slot combinations, replacement order and rematch reset. Classic has zero active cards and no draft countdown.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
