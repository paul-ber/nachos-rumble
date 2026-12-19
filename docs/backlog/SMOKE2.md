---
id: "SMOKE2"
title: "Exercise the network impairment matrix"
milestone: "M1"
size: "M"
depends_on: ["SMOKE1", "NET3"]
design: "../design/16-verification.md"
acceptance_criteria: ["[CI] All nine normal cases converge on identical final rounds and scores. Archive corrections and packet counts. Record the stress case separately."]
verification_commands: ["./scripts/lint", "./scripts/smoke --strict"]
---

# Exercise the network impairment matrix

[Design and constraints](../design/16-verification.md) · M1 · Size M

**Prerequisites** · [SMOKE1](SMOKE1.md), [NET3](NET3.md)

## Verification

[CI] All nine normal cases converge on identical final rounds and scores. Archive corrections and packet counts. Record the stress case separately.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
