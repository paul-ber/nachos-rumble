---
id: "QA1"
title: "Build seeded simulation fixtures"
milestone: "M1"
size: "S"
depends_on: ["CORE2"]
design: "../design/16-verification.md"
acceptance_criteria: ["[CI] The same command stream produces an identical score history in two fresh processes. Corrupting one expected tick reports the first mismatch with its seed."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Build seeded simulation fixtures

[Design and constraints](../design/16-verification.md) · M1 · Size S

**Prerequisites** · [CORE2](CORE2.md)

## Verification

[CI] The same command stream produces an identical score history in two fresh processes. Corrupting one expected tick reports the first mismatch with its seed.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
