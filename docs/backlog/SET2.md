---
id: "SET2"
title: "Expose display presets and fallback handling"
milestone: "M1"
size: "M"
depends_on: ["SET1", "UI1"]
design: "../design/10-settings.md"
acceptance_criteria: ["[local] Test all three presets, unsupported upscaling fallback and the 15-second display rollback. Save a per-platform list of available filters and captures."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Expose display presets and fallback handling

[Design and constraints](../design/10-settings.md) · M1 · Size M

**Prerequisites** · [SET1](SET1.md), [UI1](UI1.md)

## Verification

[local] Test all three presets, unsupported upscaling fallback and the 15-second display rollback. Save a per-platform list of available filters and captures.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
