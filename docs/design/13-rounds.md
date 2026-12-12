# 13 · Round rules and comeback draft

**Size L** · Game design · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0005](../adr/0005-backend-services.md)

## Player-experience goal

Even the player in last place shapes the next round. The group can switch to Classic for a simpler rematch.

## Approach and rejected alternatives

Use a host-controlled sequence of Ready, Countdown, Live, RoundResult, Draft and MatchResult. Start with 90 seconds per round, configurable from 60 to 120. Grant one point for an elimination, none for a fall. Reset round points after the draft and keep cumulative match points. Shared top scores tie at the end. Rank safe spawn markers by occupancy, separation and visibility, with a stable seeded tie break.

Last place by round points drafts one of three cards for 15 seconds. Rotate tied pickers by least recent turn then slot. If absent or timed out, the server selects the first offered card. Skip the draft after round seven and in Classic. Clear all modifiers on rematch.

| Slot | Card A | Card B |
| --- | --- | --- |
| Movement | Moon Boots adds hang time | Quick Feet increases pace |
| Floor | Salsa Slide keeps momentum | Sticky Steps shortens stops |
| Celebration | Confetti Jump gives a bonus hop after scoring | Encore gives a bonus hop after respawn |

Offer one inactive card per slot, replacing that slot only. Always leave three choices even late in the match. Unlimited stacking risks contradictory movement rules. Compose floor, movement and temporary bonuses in this fixed order.

## Data structures and tunables

ModeDefinition contains duration, score strategy, spawn strategy, objective provider and draft policy. Store eight scores, three modifier IDs, seed and deadline ticks. Evaluate spawn candidates in O(markers × players). Later team deathmatch, Gunfight, hill control and Hardpoint can replace scoring and objective strategies.

## Network implications

Only the server advances phases and confirms selections. Reliable messages carry round, state revision, server deadline and card IDs. Reject stale or non-picker responses. Late joiners receive current state and observe until next round.

## Performance budget

Reserve **0.10 ms** main-thread time per frame, **8 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Original game rules and C# data. No external service or progression database. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[MODE1](../backlog/MODE1.md)** · Run seven rounds with 2, 4 and 8 participants. Check tied winners, falls, occupied spawn markers, cumulative scores and clean rematch.
- [CI] **[MODE2](../backlog/MODE2.md)** · Across 1,000 seeds each of six drafts offers three legal choices. Tied pickers rotate. Duplicate votes, wrong pickers, disconnection and timeout produce one resolution.
- [CI] **[MODE3](../backlog/MODE3.md)** · Test all eight full slot combinations, replacement order and rematch reset. Classic has zero active cards and no draft countdown.
- [playtest] **[MODE4](../backlog/MODE4.md)** · Counterbalance mode order between two groups. Record rematches and picker distribution. Each group recalls at least one interaction and identifies the active rules.

## Risks

A trailing player may dislike repeated picks. Rotate tied turns and record who receives them.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0005](../adr/0005-backend-services.md)

## Assumptions

Both free-for-all variants last seven rounds.

## Open Questions

Do modifiers produce more rematches than Classic without compromising movement comfort?

## Confidence

High for the finite rule set. Enjoyment needs paired sessions.
