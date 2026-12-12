---
id: "PERF3"
title: "Measure the 240 FPS stretch goal"
milestone: "M1"
size: "S"
depends_on: ["PERF2"]
design: "../design/15-performance.md"
acceptance_criteria: ["[local] Report twelve matched captures on the RTX 5070 and 7800X3D against 1000/240 ms. Mark unavailable hardware blocked and distinguish stretch misses from baseline failures."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Measure the 240 FPS stretch goal

[Design and constraints](../design/15-performance.md) · M1 · Size S

**Prerequisites** · [PERF2](PERF2.md)

## Verification

[local] Report twelve matched captures on the RTX 5070 and 7800X3D against 1000/240 ms. Mark unavailable hardware blocked and distinguish stretch misses from baseline failures.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
