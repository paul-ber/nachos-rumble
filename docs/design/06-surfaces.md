# 06 · Footsteps and surfaces

**Size S** · World effects · [ADR-0008](../adr/0008-audio-stack.md), [ADR-0007](../adr/0007-animation-pipeline.md)

## Player-experience goal

Hear someone cross from tile to sand and see a short trail behind them.

## Approach and rejected alternatives

Sample ground at contact from the controller or a short foot query. Accumulate traveled distance, select a stride by gait and emit only grounded contacts. Pool sand decals, fade the oldest first and vary dust by speed. Mesh deformation would add terrain updates and persistence the game never uses.

## Data structures and tunables

SurfaceTable maps collider material IDs to sand, stone, wood, metal or a quiet fallback. Each entry holds stride length, sample variations, dust color, footprint lifespan and impact set. A 64-entry circular pool supports constant-time reuse. Limit to 16 visible marks and four particle batches.

## Network implications

Clients derive contacts from interpolated movement. Ignore teleports and reconciled distance. Never send footprint, footstep or surface messages.

## Performance budget

Reserve **0.11 ms** main-thread time per frame, **12 MiB** resident memory and **20 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Original or manifest-approved CC0 samples. Built-in URP effects and physics, no paid library. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[SURF1](../backlog/SURF1.md)** · Cross all four materials at two speeds, jump and teleport. Assert exactly the expected contact sequence with no airborne or correction sounds.
- [local] **[SURF2](../backlog/SURF2.md)** · Walk 500 steps. Only sand receives tracks, at most 16 remain visible, and no extra network bytes appear during the capture.

## Risks

Jitter can double a footfall or place a decal on a wall.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0008](../adr/0008-audio-stack.md), [ADR-0007](../adr/0007-animation-pipeline.md)

## Assumptions

Surface cues are cosmetic.

## Open Questions

Does a short sand trail distract at maximum movement speed?

## Confidence

High for bounded resources, medium for perceived synchronization.
