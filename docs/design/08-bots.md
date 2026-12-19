# 08 · Server fill bots

**Size M** · AI · [ADR-0009](../adr/0009-npc-ai-architecture.md), [ADR-0006](../adr/0006-architecture-and-di.md)

## Player-experience goal

A late arrival can take a vacant place and still have an enjoyable match.

## Approach and rejected alternatives

Use utility scoring for goals and a small state machine per action. GOAP search adds unpredictable work for a small arena. Sample visible actors and recent audible events, decay memory and use authored navigation links for traversal. Agents investigate, contest objectives, recover and regroup. Model imperfect game aim with reaction delay, bounded angular changes and correlated error. No hidden state input.

## Data structures and tunables

DifficultyProfile contains reaction time, accuracy, aggression and awareness. Cache the last observation per actor. Evaluate at most two bots per tick, near at 10 Hz and distant at 2 Hz. Each scans at most seven peers. Reuse path buffers and stagger replans. Track unreachable goals and fall back to valid waypoints.

## Network implications

Server only. Feed the same command interface as a player. Replicate ordinary player state with a bot flag and no decisions. Fill empty places in either mode, yield a slot at the next safe spawn and use the same draft deadline.

## Performance budget

Reserve **0.45 ms** main-thread time per frame, **24 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Own C# decision logic. Unity AI Navigation is conditional on approval and Unity-only terms. No hosted AI, models or paid components. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[BOT1](../backlog/BOT1.md)** · A hidden actor creates no sight memory. A noise expires on schedule. All authored traversal links finish without a stuck interval longer than five seconds.
- [CI] **[BOT2](../backlog/BOT2.md)** · Across 100 seeded trials the easy profile reacts later and has greater median angular error than hard. No frame evaluates more than two bots per tick.
- [local] **[BOT3](../backlog/BOT3.md)** · For seven bots plus host, join a human, run a draft, disconnect and rematch in both modes. Check eight slots maximum, no lost score and the 0.45 ms CPU target.

## Risks

Path recalculation bursts can starve the host. Reserve this budget even before M1.5.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0009](../adr/0009-npc-ai-architecture.md), [ADR-0006](../adr/0006-architecture-and-di.md)

## Assumptions

Fill bots follow the first human playtest in M1.5.

## Open Questions

Do mixed-skill groups prefer stable difficulty or separate profiles per slot?

## Confidence

Moderate until a headless navigation bake and sustained host trace exist.
