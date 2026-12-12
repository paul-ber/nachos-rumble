---
id: "CON4"
title: "Connect bot spawning to the test registry"
milestone: "M1.5"
size: "S"
depends_on: ["CON3", "BOT3"]
design: "../design/09-console.md"
acceptance_criteria: ["[CI] A development host can fill the remaining slots once. Excess requests leave the count at eight and guests cannot change it."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Connect bot spawning to the test registry

[Design and constraints](../design/09-console.md) · M1.5 · Size S

**Prerequisites** · [CON3](CON3.md), [BOT3](BOT3.md)

## Verification

[CI] A development host can fill the remaining slots once. Excess requests leave the count at eight and guests cannot change it.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
