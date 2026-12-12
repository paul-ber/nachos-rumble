---
id: "AUDIO1"
title: "Route bounded voices through the event catalog"
milestone: "M1"
size: "M"
depends_on: ["CORE3"]
design: "../design/12-audio.md"
acceptance_criteria: ["[CI] Every listed event has a route or explicit silent placeholder. A 100-event burst uses at most 32 voices, preserves four priority slots and releases all loops on reset."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Route bounded voices through the event catalog

[Design and constraints](../design/12-audio.md) · M1 · Size M

**Prerequisites** · [CORE3](CORE3.md)

## Verification

[CI] Every listed event has a route or explicit silent placeholder. A 100-event burst uses at most 32 voices, preserves four priority slots and releases all loops on reset.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
