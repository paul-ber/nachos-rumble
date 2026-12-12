---
id: "BOOT2"
title: "Activate and prove hosted CI"
milestone: "M0"
size: "S"
depends_on: ["BOOT1"]
design: "../design/18-release.md"
acceptance_criteria: ["[local] Publish all four workflows after personal workflow authorization. Verify fast and Unity checks on a real PR and three develop artifacts. Confirm both required checks are active on both protected branches."]
verification_commands: ["./scripts/bootstrap-unity-project", "./scripts/lint", "./scripts/compile", "./scripts/test editmode", "./scripts/test playmode"]
---

# Activate and prove hosted CI

[Design and constraints](../design/18-release.md) · M0 · Size S

**Prerequisites** · [BOOT1](BOOT1.md)

## Verification

[local] Publish all four workflows after personal workflow authorization. Verify fast and Unity checks on a real PR and three develop artifacts. Confirm both required checks are active on both protected branches.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
