---
id: "ITEM1"
title: "Create the action state machine and item schema"
milestone: "M1"
size: "M"
depends_on: ["CORE4", "CORE2"]
design: "../design/04-arsenal.md"
acceptance_criteria: ["[CI] Validate missing IDs and incompatible timings. A 600-tick trace with interruption, switching and rematch returns deterministic action and resource states."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Create the action state machine and item schema

[Design and constraints](../design/04-arsenal.md) · M1 · Size M

**Prerequisites** · [CORE4](CORE4.md), [CORE2](CORE2.md)

## Verification

[CI] Validate missing IDs and incompatible timings. A 600-tick trace with interruption, switching and rematch returns deterministic action and resource states.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
