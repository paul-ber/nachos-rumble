# 15 · Frame time and profiling

**Size L** · Performance · [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md), [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0010](../adr/0010-runtime-ui-toolkit.md)

## Player-experience goal

Movement and feedback should stay smooth when the plaza is busiest.

## Approach and rejected alternatives

Use frame times. A high average can conceal visible stalls. At native 1920 × 1080 Balanced, use the same workload, no VSync, cap, upscaling, dynamic resolution or frame generation. Run the standalone player, warm up for 30 seconds, then collect **three 60-second samples for each camera and each host or client role**. The matrix totals twelve samples per machine. Use eight actors, full HUD, simultaneous party effects, rapid traversal and a round transition. Record a separate cold-load trace.

| Tier | Target hardware | p95 headroom | p99 ceiling in every run |
| --- | --- | --- | --- |
| Baseline | Six-core desktop, 16 GB, RTX 3060 or RX 6600 as provisional test classes | 7.50 ms | 1000/120 ms |
| Stretch | Ryzen 7 7800X3D and RTX 5070 | 3.75 ms | 1000/240 ms |
| Handheld | Steam Deck at 800p Low | 15 ms | 1000/60 ms |

Use exact fractions when evaluating. A stretch miss is a tracked finding. A baseline miss blocks the baseline claim. The Apple Silicon Mac gets a separate compatibility trace. Never extrapolate from editor FPS to desktop hardware classes.

**Procedure** · Use MCP to load the scripted fixture, check console errors and save reference views. Build with `./scripts/build windows`, `linux` or `macos`. The proposed harness launches the player with a seed, role, camera and output directory. Use a development capture for CPU, GPU and allocation attribution. Repeat in a release player for sign-off. Store anonymized CSV and summary artifacts with build SHA, driver, settings, run ID, version and raw sample counts. Do not publish system names or paths.

## Data structures and tunables

FrameSample holds monotonic timestamp, frame duration, main and render thread times, GPU time where supported, draw count, allocations and pool high-water marks. Write into a fixed ring and flush between runs. Calculate nearest-rank percentiles on each run separately. Missing GPU counters are inconclusive for GPU attribution.

The [budget table](../roadmap.md#frame-budget) is inclusive of host bots. Feature CPU figures are non-overlapping main-thread markers. Reserve the remainder up to 6 ms for engine and submission on the busiest tick frame. Set GPU and render-thread ceilings of 7.5 and 5 ms respectively. These overlap the main thread. For 240 FPS first try half those ceilings and measure tick frames separately. Bound total process memory to 2 GiB, graphics memory to 2 GiB, scene draws to 300 and recurring managed allocations in gameplay to 0 B/frame.

## Network implications

Use real clients or scripted test peers at the same network rate in each run. Collect counters locally. Upload no telemetry. Track host cost separately from client presentation.

## Performance budget

Reserve **0.05 ms** main-thread time per frame, **16 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Built-in Unity tools, original measurement harness, standard CI runners for functional checks. No paid GPU runners or self-hosted public CI. Compare hardware captures only on matched hardware. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[PERF1](../backlog/PERF1.md)** · Synthetic traces produce exact nearest-rank p95 and p99. Reject missing roles, mixed hardware, dropped samples and injected 6% regressions. A clean baseline remains green.
- [local] **[PERF2](../backlog/PERF2.md)** · Collect all twelve runs per baseline machine. Each p99 is at most 1000/120 ms with zero steady hot-path allocation. Report p95, worst stalls, CPU, GPU, memory and draw counts.
- [local] **[PERF3](../backlog/PERF3.md)** · Report twelve matched captures on the RTX 5070 and 7800X3D against 1000/240 ms. Mark unavailable hardware blocked and distinguish stretch misses from baseline failures.
- [local] **[PERF4](../backlog/PERF4.md)** · Run seven fill bots and one host in both views. Compare against baseline host captures and flag p99 growth above 5% or any budget violation.

## Risks

A fixed tick landing on every fourth display frame may still dominate p99 at 240 FPS. Profile that frame before reducing visual quality.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md), [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0010](../adr/0010-runtime-ui-toolkit.md)

## Assumptions

All figures are proposed ceilings until captured on real hardware.

## Open Questions

Which subsystem first exhausts the 4.17 ms stretch envelope?

## Confidence

High for the arithmetic. No frame rate has been demonstrated.
