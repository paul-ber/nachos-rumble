---
id: "UI3"
title: "Bind the combat HUD and scoreboard"
milestone: "M1"
size: "M"
depends_on: ["UI1", "MODE1", "ITEM1"]
design: "../design/11-interface.md"
acceptance_criteria: ["[CI] Golden frames show eight scores, five feed entries, health, item state and a two-line caption without overlap at 100% and 150% UI scale."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Bind the combat HUD and scoreboard

[Design and constraints](../design/11-interface.md) · M1 · Size M

**Prerequisites** · [UI1](UI1.md), [MODE1](MODE1.md), [ITEM1](ITEM1.md)

## Verification

[CI] Golden frames show eight scores, five feed entries, health, item state and a two-line caption without overlap at 100% and 150% UI scale.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
