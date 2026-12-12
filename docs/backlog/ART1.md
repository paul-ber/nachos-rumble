---
id: "ART1"
title: "Validate all 14 original model imports"
milestone: "M1"
size: "S"
depends_on: ["BOOT2"]
design: "../design/17-content.md"
acceptance_criteria: ["[local] Compare all source and destination hashes to the manifest, inspect the avatar and accessories, record scale, material slots and missing references, and capture a turntable."]
verification_commands: ["./scripts/lint", "./scripts/asset-hygiene", "git lfs fsck", "./scripts/test editmode"]
---

# Validate all 14 original model imports

[Design and constraints](../design/17-content.md) · M1 · Size S

**Prerequisites** · [BOOT2](BOOT2.md)

## Verification

[local] Compare all source and destination hashes to the manifest, inspect the avatar and accessories, record scale, material slots and missing references, and capture a turntable.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
