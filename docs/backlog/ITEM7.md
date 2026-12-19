---
id: "ITEM7"
title: "Run the roster recognition test"
milestone: "M1"
size: "S"
depends_on: ["ITEM5", "ITEM6"]
design: "../design/04-arsenal.md"
acceptance_criteria: ["[playtest] Cover all 24 view and item combinations. After one practice round at least three of four listeners distinguish ten choices from short unlabeled captures. Record all confusions."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Run the roster recognition test

[Design and constraints](../design/04-arsenal.md) · M1 · Size S

**Prerequisites** · [ITEM5](ITEM5.md), [ITEM6](ITEM6.md)

## Verification

[playtest] Cover all 24 view and item combinations. After one practice round at least three of four listeners distinguish ten choices from short unlabeled captures. Record all confusions.

Run the scenario with friends. Attach anonymized notes, build ID, counts and any dissenting feedback. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
