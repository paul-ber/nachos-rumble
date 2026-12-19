---
id: "ART2"
title: "Rebuild the palette and assign item visuals"
milestone: "M1"
size: "M"
depends_on: ["ART1", "CORE4"]
design: "../design/17-content.md"
acceptance_criteria: ["[local] Inspect all eleven imported meshes with original materials and create the additional party silhouettes. Twelve selected presentation pairs resolve without missing textures or duplicate IDs."]
verification_commands: ["./scripts/lint", "./scripts/asset-hygiene", "git lfs fsck", "./scripts/test editmode"]
---

# Rebuild the palette and assign item visuals

[Design and constraints](../design/17-content.md) · M1 · Size M

**Prerequisites** · [ART1](ART1.md), [CORE4](CORE4.md)

## Verification

[local] Inspect all eleven imported meshes with original materials and create the additional party silhouettes. Twelve selected presentation pairs resolve without missing textures or duplicate IDs.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
