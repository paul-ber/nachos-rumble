---
id: "BOT3"
title: "Backfill both modes and hand off guest slots"
milestone: "M1.5"
size: "M"
depends_on: ["BOT2", "MODE2", "NET1"]
design: "../design/08-bots.md"
acceptance_criteria: ["[local] For seven bots plus host, join a human, run a draft, disconnect and rematch in both modes. Check eight slots maximum, no lost score and the 0.45 ms CPU target."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Backfill both modes and hand off guest slots

[Design and constraints](../design/08-bots.md) · M1.5 · Size M

**Prerequisites** · [BOT2](BOT2.md), [MODE2](MODE2.md), [NET1](NET1.md)

## Verification

[local] For seven bots plus host, join a human, run a draft, disconnect and rematch in both modes. Check eight slots maximum, no lost score and the 0.45 ms CPU target.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
