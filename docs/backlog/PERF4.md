---
id: "PERF4"
title: "Repeat host traces with fill bots"
milestone: "M1.5"
size: "S"
depends_on: ["PERF2", "BOT3"]
design: "../design/15-performance.md"
acceptance_criteria: ["[local] Run seven fill bots and one host in both views. Compare against baseline host captures and flag p99 growth above 5% or any budget violation."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Repeat host traces with fill bots

[Design and constraints](../design/15-performance.md) · M1.5 · Size S

**Prerequisites** · [PERF2](PERF2.md), [BOT3](BOT3.md)

## Verification

[local] Run seven fill bots and one host in both views. Compare against baseline host captures and flag p99 growth above 5% or any budget violation.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
