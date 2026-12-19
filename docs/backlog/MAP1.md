---
id: "MAP1"
title: "Generate the range and modular layout validator"
milestone: "M1"
size: "M"
depends_on: ["CORE4", "CAM1"]
design: "../design/14-maps.md"
acceptance_criteria: ["[local] Regenerate twice with stable IDs. Reject disconnected layouts. Walk stairs, both corner fixtures and the material strip in both views."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Generate the range and modular layout validator

[Design and constraints](../design/14-maps.md) · M1 · Size M

**Prerequisites** · [CORE4](CORE4.md), [CAM1](CAM1.md)

## Verification

[local] Regenerate twice with stable IDs. Reject disconnected layouts. Walk stairs, both corner fixtures and the material strip in both views.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
