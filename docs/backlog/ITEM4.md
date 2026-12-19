---
id: "ITEM4"
title: "Add the developer curve preview"
milestone: "M1"
size: "S"
depends_on: ["ITEM3"]
design: "../design/04-arsenal.md"
acceptance_criteria: ["[CI] Changing one preview parameter exports only its changed value. A release assembly inspection finds no preview menu or write command."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Add the developer curve preview

[Design and constraints](../design/04-arsenal.md) · M1 · Size S

**Prerequisites** · [ITEM3](ITEM3.md)

## Verification

[CI] Changing one preview parameter exports only its changed value. A release assembly inspection finds no preview menu or write command.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
