# 03 · Movement and camera switching

**Size L** · Gameplay · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0007](../adr/0007-animation-pipeline.md)

## Player-experience goal

The plaza feels equally responsive from inside the character and behind the shoulder.

## Approach and rejected alternatives

Run a swept capsule controller with ground acceleration, separate air steering, slope limits and step smoothing. Buffer jump and allow a short grace period at ledges. Keep look input at render rate and sample the result into the next tick. Prefer an explicit movement step over forces whose timing varies with the physics scene.

Switch views without resetting orientation, movement, zoom or current action. Retract a shoulder camera with a sphere sweep and ease back out. Hide local head and hat in first person while retaining a shadow. Resolve the reticle against the character's shared view origin. Show an obstruction indicator when the shoulder view diverges. Suppress opponent presentation when only the offset camera sees past cover. Preserve the same visibility checks during blending.

## Data structures and tunables

MovementProfile holds acceleration, deceleration, slope, step height, jump buffer and grace ticks. CameraProfile stores field of view, offsets, shoulder sign, clipping radius and transition time. One controller state per player. Test up to seven opponents with bounded visibility queries.

## Network implications

Send movement buttons, axes and orientation within the input record. Validate results on the server. Camera offsets and shoulder choice are local. Both views use identical simulation queries.

## Performance budget

Reserve **0.35 ms** main-thread time per frame, **8 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Unity Input System and physics under the project engine terms. No camera package, external assets or service required. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[MOVE1](../backlog/MOVE1.md)** · Replay ramps, stairs, low ceilings and ledges at three render rates. Jump buffering expires on the configured tick and final positions agree within 1 cm.
- [CI] **[CAM1](../backlog/CAM1.md)** · Switch 100 times while moving through a narrow doorway. No extra movement, interrupted action, clipped near plane or visible local hat in first person.
- [CI] **[CAM2](../backlog/CAM2.md)** · In paired left and right blind-corner fixtures, shoulder switching never reveals a hidden opponent or changes the authoritative result for identical inputs.
- [playtest] **[CAM3](../backlog/CAM3.md)** · Each tester completes a round in both views, rates control at least 4/5 and reports any accidental view changes, obstruction or unfair visibility.

## Risks

Cover near thin walls and wide hats can hide the reticle or reveal information while blending.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0007](../adr/0007-animation-pipeline.md)

## Assumptions

Camera choice is personal in both M1 modes.

## Open Questions

Is shoulder swapping comfortable on a controller with the default binds?

## Confidence

Medium until the corner and stair fixtures are played at both frame rates.
