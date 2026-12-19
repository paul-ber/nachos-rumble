---
id: "CORE3"
title: "Scope event queues and pools to one match"
milestone: "M1"
size: "M"
depends_on: ["CORE2"]
design: "../design/01-architecture.md"
acceptance_criteria: ["[CI] After 50 rematches listener and pool counts return to baseline. Forced cosmetic overflow increments a counter without losing a score."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Scope event queues and pools to one match

[Design and constraints](../design/01-architecture.md) · M1 · Size M

**Prerequisites** · [CORE2](CORE2.md)

## Verification

[CI] After 50 rematches listener and pool counts return to baseline. Forced cosmetic overflow increments a counter without losing a score.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
