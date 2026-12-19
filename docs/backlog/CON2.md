---
id: "CON2"
title: "Build console input and local configuration"
milestone: "M1"
size: "M"
depends_on: ["CON1", "UI1"]
design: "../design/09-console.md"
acceptance_criteria: ["[local] Complete a command, recall it, rebind a key and restart with a malformed autoexec line. Valid saved values survive and gameplay input pauses while typing."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Build console input and local configuration

[Design and constraints](../design/09-console.md) · M1 · Size M

**Prerequisites** · [CON1](CON1.md), [UI1](UI1.md)

## Verification

[local] Complete a command, recall it, rebind a key and restart with a malformed autoexec line. Valid saved values survive and gameplay input pauses while typing.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
