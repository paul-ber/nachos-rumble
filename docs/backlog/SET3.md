---
id: "SET3"
title: "Bind controls and accessibility preferences"
milestone: "M1"
size: "M"
depends_on: ["SET1", "UI1"]
design: "../design/10-settings.md"
acceptance_criteria: ["[local] Rebind a movement action, resolve a conflict, adjust FOV and audio, toggle hold behavior and restart. All choices persist and resetting one section preserves the others."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Bind controls and accessibility preferences

[Design and constraints](../design/10-settings.md) · M1 · Size M

**Prerequisites** · [SET1](SET1.md), [UI1](UI1.md)

## Verification

[local] Rebind a movement action, resolve a conflict, adjust FOV and audio, toggle hold behavior and restart. All choices persist and resetting one section preserves the others.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
