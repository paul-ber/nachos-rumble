---
id: "QA3"
title: "Rehearse three desktop builds"
milestone: "M1"
size: "S"
depends_on: ["SMOKE2", "QA2", "REL1", "UI2", "MAP2"]
design: "../design/16-verification.md"
acceptance_criteria: ["[local] A fresh Windows, Mac and Linux install each joins, finishes a round and returns to the lobby. Attach build identifiers and sanitized logs."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Rehearse three desktop builds

[Design and constraints](../design/16-verification.md) · M1 · Size S

**Prerequisites** · [SMOKE2](SMOKE2.md), [QA2](QA2.md), [REL1](REL1.md), [UI2](UI2.md), [MAP2](MAP2.md)

## Verification

[local] A fresh Windows, Mac and Linux install each joins, finishes a round and returns to the lobby. Attach build identifiers and sanitized logs.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
