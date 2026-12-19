---
id: "UI4"
title: "Present the draft and results"
milestone: "M1"
size: "S"
depends_on: ["UI3", "MODE2"]
design: "../design/11-interface.md"
acceptance_criteria: ["[playtest] Four testers each identify the picker, effect and deadline without coaching and reach rematch in one action. Check once with sound muted."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Present the draft and results

[Design and constraints](../design/11-interface.md) · M1 · Size S

**Prerequisites** · [UI3](UI3.md), [MODE2](MODE2.md)

## Verification

[playtest] Four testers each identify the picker, effect and deadline without coaching and reach rematch in one action. Check once with sound muted.

Run the scenario with friends. Attach anonymized notes, build ID, counts and any dissenting feedback. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
