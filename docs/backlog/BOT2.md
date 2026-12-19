---
id: "BOT2"
title: "Score goals and apply difficulty profiles"
milestone: "M1.5"
size: "M"
depends_on: ["BOT1", "ITEM2"]
design: "../design/08-bots.md"
acceptance_criteria: ["[CI] Across 100 seeded trials the easy profile reacts later and has greater median angular error than hard. No frame evaluates more than two bots per tick."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Score goals and apply difficulty profiles

[Design and constraints](../design/08-bots.md) · M1.5 · Size M

**Prerequisites** · [BOT1](BOT1.md), [ITEM2](ITEM2.md)

## Verification

[CI] Across 100 seeded trials the easy profile reacts later and has greater median angular error than hard. No frame evaluates more than two bots per tick.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
