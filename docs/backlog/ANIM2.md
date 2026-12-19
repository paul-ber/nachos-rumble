---
id: "ANIM2"
title: "Layer item poses and hand targets"
milestone: "M1"
size: "M"
depends_on: ["ANIM1", "ITEM1"]
design: "../design/05-animation.md"
acceptance_criteria: ["[local] Inspect transitions while running and turning in both views. The supporting hand stays within 3 cm of its marked target on the reference pose."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Layer item poses and hand targets

[Design and constraints](../design/05-animation.md) · M1 · Size M

**Prerequisites** · [ANIM1](ANIM1.md), [ITEM1](ITEM1.md)

## Verification

[local] Inspect transitions while running and turning in both views. The supporting hand stays within 3 cm of its marked target on the reference pose.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
