---
id: "MODE2"
title: "Implement draft offers and deadlines"
milestone: "M1"
size: "M"
depends_on: ["MODE1", "NET1"]
design: "../design/13-rounds.md"
acceptance_criteria: ["[CI] Across 1,000 seeds each of six drafts offers three legal choices. Tied pickers rotate. Duplicate votes, wrong pickers, disconnection and timeout produce one resolution."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Implement draft offers and deadlines

[Design and constraints](../design/13-rounds.md) · M1 · Size M

**Prerequisites** · [MODE1](MODE1.md), [NET1](NET1.md)

## Verification

[CI] Across 1,000 seeds each of six drafts offers three legal choices. Tied pickers rotate. Duplicate votes, wrong pickers, disconnection and timeout produce one resolution.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
