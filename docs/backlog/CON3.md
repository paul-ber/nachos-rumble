---
id: "CON3"
title: "Scope developer commands to private test sessions"
milestone: "M1"
size: "S"
depends_on: ["CON1", "NET1"]
design: "../design/09-console.md"
acceptance_criteria: ["[CI] Verify guest, host and developer permissions with sv_cheats off and on. Rematch resets it. Release builds contain none of the five test commands."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Scope developer commands to private test sessions

[Design and constraints](../design/09-console.md) · M1 · Size S

**Prerequisites** · [CON1](CON1.md), [NET1](NET1.md)

## Verification

[CI] Verify guest, host and developer permissions with sv_cheats off and on. Rematch resets it. Release builds contain none of the five test commands.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
