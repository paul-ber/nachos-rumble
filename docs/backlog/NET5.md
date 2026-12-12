---
id: "NET5"
title: "Implement private join codes and cleanup"
milestone: "M1"
size: "M"
depends_on: ["NET4"]
design: "../design/02-networking.md"
acceptance_criteria: ["[local] On two different residential networks join by code, cancel, retry, then expire the room. Confirm all guest reservations clear and no codes appear in logs."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Implement private join codes and cleanup

[Design and constraints](../design/02-networking.md) · M1 · Size M

**Prerequisites** · [NET4](NET4.md)

## Verification

[local] On two different residential networks join by code, cancel, retry, then expire the room. Confirm all guest reservations clear and no codes appear in logs.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
