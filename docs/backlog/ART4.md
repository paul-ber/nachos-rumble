---
id: "ART4"
title: "Automate import policy regression tests"
milestone: "M1"
size: "S"
depends_on: ["ART1"]
design: "../design/17-content.md"
acceptance_criteria: ["[CI] A wrong texture setting, absent approval on a legacy import and an invalid LFS pointer each fail their own fixture. Reimporting valid assets preserves GUIDs."]
verification_commands: ["./scripts/lint", "./scripts/asset-hygiene", "git lfs fsck", "./scripts/test editmode"]
---

# Automate import policy regression tests

[Design and constraints](../design/17-content.md) · M1 · Size S

**Prerequisites** · [ART1](ART1.md)

## Verification

[CI] A wrong texture setting, absent approval on a legacy import and an invalid LFS pointer each fail their own fixture. Reimporting valid assets preserves GUIDs.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
