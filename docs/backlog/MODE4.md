---
id: "MODE4"
title: "Compare Classic with Rumble"
milestone: "M1"
size: "S"
depends_on: ["MODE3", "UI4", "MAP2"]
design: "../design/13-rounds.md"
acceptance_criteria: ["[playtest] Counterbalance mode order between two groups. Record rematches and picker distribution. Each group recalls at least one interaction and identifies the active rules."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Compare Classic with Rumble

[Design and constraints](../design/13-rounds.md) · M1 · Size S

**Prerequisites** · [MODE3](MODE3.md), [UI4](UI4.md), [MAP2](MAP2.md)

## Verification

[playtest] Counterbalance mode order between two groups. Record rematches and picker distribution. Each group recalls at least one interaction and identifies the active rules.

Run the scenario with friends. Attach anonymized notes, build ID, counts and any dissenting feedback. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
