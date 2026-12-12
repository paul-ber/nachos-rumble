---
id: "SET1"
title: "Persist versioned user preferences"
milestone: "M1"
size: "S"
depends_on: ["CORE1"]
design: "../design/10-settings.md"
acceptance_criteria: ["[CI] Round-trip a profile, migrate an older schema and reject truncated JSON. Invalid numbers clamp safely and previous valid preferences survive."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Persist versioned user preferences

[Design and constraints](../design/10-settings.md) · M1 · Size S

**Prerequisites** · [CORE1](CORE1.md)

## Verification

[CI] Round-trip a profile, migrate an older schema and reject truncated JSON. Invalid numbers clamp safely and previous valid preferences survive.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
