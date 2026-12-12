---
id: "ITEM2"
title: "Resolve immediate and party actions"
milestone: "M1"
size: "M"
depends_on: ["ITEM1", "NET3"]
design: "../design/04-arsenal.md"
acceptance_criteria: ["[CI] Replay a delayed confirmation and a full 32-object pool. Outcomes agree across peers and each effect ends once with no leaked objects."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Resolve immediate and party actions

[Design and constraints](../design/04-arsenal.md) · M1 · Size M

**Prerequisites** · [ITEM1](ITEM1.md), [NET3](NET3.md)

## Verification

[CI] Replay a delayed confirmation and a full 32-object pool. Outcomes agree across peers and each effect ends once with no leaked objects.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
