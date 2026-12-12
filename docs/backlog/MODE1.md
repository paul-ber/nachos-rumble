---
id: "MODE1"
title: "Run Classic free-for-all and safe spawns"
milestone: "M1"
size: "M"
depends_on: ["CORE2", "CORE4"]
design: "../design/13-rounds.md"
acceptance_criteria: ["[CI] Run seven rounds with 2, 4 and 8 participants. Check tied winners, falls, occupied spawn markers, cumulative scores and clean rematch."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Run Classic free-for-all and safe spawns

[Design and constraints](../design/13-rounds.md) · M1 · Size M

**Prerequisites** · [CORE2](CORE2.md), [CORE4](CORE4.md)

## Verification

[CI] Run seven rounds with 2, 4 and 8 participants. Check tied winners, falls, occupied spawn markers, cumulative scores and clean rematch.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
