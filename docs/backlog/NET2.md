---
id: "NET2"
title: "Predict movement and reconcile acknowledged inputs"
milestone: "M1"
size: "M"
depends_on: ["NET1", "MOVE1"]
design: "../design/02-networking.md"
acceptance_criteria: ["[CI] At 90 ms RTT and 2% packet loss a stopped player converges within 5 cm in 500 ms on ten seeded runs. Duplicate input produces one action."]
verification_commands: ["./scripts/lint", "./scripts/test editmode", "./scripts/test playmode"]
---

# Predict movement and reconcile acknowledged inputs

[Design and constraints](../design/02-networking.md) · M1 · Size M

**Prerequisites** · [NET1](NET1.md), [MOVE1](MOVE1.md)

## Verification

[CI] At 90 ms RTT and 2% packet loss a stopped player converges within 5 cm in 500 ms on ten seeded runs. Duplicate input produces one action.

Attach the named test results and failure-case output. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
