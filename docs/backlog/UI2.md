---
id: "UI2"
title: "Connect the host and join screens"
milestone: "M1"
size: "M"
depends_on: ["UI1", "NET5"]
design: "../design/11-interface.md"
acceptance_criteria: ["[local] Join by pasting a code, recover from full, expired and mismatch states, cancel and retry. Focus returns to the correct control each time."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Connect the host and join screens

[Design and constraints](../design/11-interface.md) · M1 · Size M

**Prerequisites** · [UI1](UI1.md), [NET5](NET5.md)

## Verification

[local] Join by pasting a code, recover from full, expired and mismatch states, cancel and retry. Focus returns to the correct control each time.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
