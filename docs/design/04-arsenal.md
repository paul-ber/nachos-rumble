# 04 · The twelve-item roster and game feedback

**Size L** · Gameplay and presentation · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0007](../adr/0007-animation-pipeline.md), [ADR-0008](../adr/0008-audio-stack.md)

## Player-experience goal

Players recognize a choice by its rhythm, silhouette and sound in either camera.

## Approach and rejected alternatives

Propose eight familiar arcade choices and four party originals. The first eight presentation roles are Quickstep, Double Take, Drumroll, Spotlight, Countdown, Echo, Popcorn and Encore. Differentiate them by immediate response, paired beats, sustained rhythm, focus, a delayed cue, a repeated sound, a scattered visual burst and a finishing flourish respectively. The party options are Salsa Splash (slippery patch), Piñata Pop (bouncing sweets), Lime Loop (returning ring) and Soda Rush (foam trail). Use the existing art where it reads well. Do not force every mesh into the first lineup.

Choose immediate game queries for the first family and simulated arcade projectiles for the second. Use separate view and world presentation rigs. Blend draw, reload and inspect clips with hand IK, sway, bob, inertia, landing motion, aim transitions, damped recoil and optional trauma shake. Pool tracers, hit markers and surface-specific particles, marks and audio. Give instant local feedback and reserve score confirmation for server events. A single shared first-person mesh transform would distort remote poses.

### Proposed play identities

The familiar eight use immediate game queries. Give each a gameplay distinction that a tester can describe with the sound muted.

| Choice | Visible behavior | Trade-off to test |
| --- | --- | --- |
| Quickstep | Instant single pulse with a brief speed bonus on a confirmed tag | A missed beat costs the bonus |
| Double Take | A pair of pulses separated by one short beat | Both beats share one commitment |
| Drumroll | A continuous stream builds a visible heat meter | A full meter forces a pause |
| Spotlight | A narrow focus view highlights the last tagged opponent while visible | Less peripheral awareness |
| Countdown | Holding builds three visible charge stages | Releasing early spends the stored stage |
| Echo | A delayed repeat appears at the original marked point | The repeat is telegraphed to everyone |
| Popcorn | A short fan of comic pops | Only one confirmation per target per event |
| Encore | An elimination grants one immediate extra use | The bonus expires at round end |

Party objects also need distinct outcomes. Salsa leaves a temporary slip zone, Piñata produces collectible score-neutral speed sweets, Lime retraces its path once and Soda paints a short accelerating trail. Limit movement buffs to the greatest active value. Clear every object at round transition. Test each against all eight full modifier combinations.

## Data structures and tunables

ItemDefinition contains stable ID, family, action timings, resource cost, effect ID, two presentation references, clip set, grip poses, motion curves, mix snapshots and accessibility multipliers. Index by ID in O(1). Bound active party objects to 32. A developer-only panel previews curves and exports a diff. Shipping builds exclude that panel.

## Network implications

The host owns action state, resources, projectiles, impact and scoring. Replicate action ID, tick, random seed and confirmed surface event in the shared event allowance. Suppress duplicate predicted feedback on reconciliation. Resolve visual and near/far environment audio locally.

## Performance budget

Reserve **0.38 ms** main-thread time per frame, **100 MiB** resident memory and **42 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Owner-approved meshes via LFS and original C# and effects. Use engine Playables. Animation Rigging remains conditional on approval. No audio from the legacy game. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[ITEM1](../backlog/ITEM1.md)** · Validate missing IDs and incompatible timings. A 600-tick trace with interruption, switching and rematch returns deterministic action and resource states.
- [CI] **[ITEM2](../backlog/ITEM2.md)** · Replay a delayed confirmation and a full 32-object pool. Outcomes agree across peers and each effect ends once with no leaked objects.
- [local] **[ITEM3](../backlog/ITEM3.md)** · Capture one action in both views for each family. Verify draw, reload, inspect, motion reduction, near and far mixes, surface effects and one marker per confirmed event.
- [CI] **[ITEM4](../backlog/ITEM4.md)** · Changing one preview parameter exports only its changed value. A release assembly inspection finds no preview menu or write command.
- [local] **[ITEM5](../backlog/ITEM5.md)** · Load eight distinct IDs with complete clips, sounds and both view references. Capture one uninterrupted equip and action cycle for each view and each ID.
- [local] **[ITEM6](../backlog/ITEM6.md)** · Salsa, Piñata, Lime and Soda all have distinct effects. Verify expiry, round cleanup and readability from both views.
- [playtest] **[ITEM7](../backlog/ITEM7.md)** · Cover all 24 view and item combinations. After one practice round at least three of four listeners distinguish ten choices from short unlabeled captures. Record all confusions.

## Risks

Distinct behavior can take longer than mesh import. Test recognition before adding expensive effects.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0007](../adr/0007-animation-pipeline.md), [ADR-0008](../adr/0008-audio-stack.md)

## Assumptions

Twelve is a launch target for the first friends build.

## Open Questions

Which eight silhouettes remain distinct when reduced to inventory size?

## Confidence

Roster size is approved. Names, readability and balance are proposals.
