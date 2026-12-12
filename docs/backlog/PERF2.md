---
id: "PERF2"
title: "Capture the 120 FPS hardware matrix"
milestone: "M1"
size: "M"
depends_on: ["PERF1", "SMOKE1", "MAP2", "UI3", "ITEM6", "ITEM5", "MODE3", "SURF2", "AUDIO2", "SET2", "ANIM3"]
design: "../design/15-performance.md"
acceptance_criteria: ["[local] Collect all twelve runs per baseline machine. Each p99 is at most 1000/120 ms with zero steady hot-path allocation. Report p95, worst stalls, CPU, GPU, memory and draw counts."]
verification_commands: ["./scripts/lint", "./scripts/test playmode"]
---

# Capture the 120 FPS hardware matrix

[Design and constraints](../design/15-performance.md) · M1 · Size M

**Prerequisites** · [PERF1](PERF1.md), [SMOKE1](SMOKE1.md), [MAP2](MAP2.md), [UI3](UI3.md), [ITEM6](ITEM6.md), [ITEM5](ITEM5.md), [MODE3](MODE3.md), [SURF2](SURF2.md), [AUDIO2](AUDIO2.md), [SET2](SET2.md), [ANIM3](ANIM3.md)

## Verification

[local] Collect all twelve runs per baseline machine. Each p99 is at most 1000/120 ms with zero steady hot-path allocation. Report p95, worst stalls, CPU, GPU, memory and draw counts.

Record the build, procedure, expected and observed result. Attach a capture or log. Run the commands in the front matter as supporting checks. A passing suite alone cannot establish a manual or playtest result.
