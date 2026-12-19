# 05 · Full-body animation

**Size M** · Animation · [ADR-0007](../adr/0007-animation-pipeline.md), [ADR-0006](../adr/0006-architecture-and-di.md)

## Player-experience goal

Watch a friend turn, jump or switch items and instantly recognize the action.

## Approach and rejected alternatives

Build one Playables graph per visible fighter. Blend idle, stride and sprint on the lower body, mask upper-body actions and add aim offsets. Apply hand IK after clips and foot placement after locomotion. Remap the simplified original hands before considering replacement geometry. A large state-machine graph would multiply transitions across twelve choices.

## Data structures and tunables

PoseSet references locomotion clips, upper-body masks, hand targets, foot offsets and action lengths. Store grounded, stride phase and action time per slot. Disable distant foot IK first and keep local animation full rate. Character draw calls belong to the arena rendering budget.

## Network implications

Read velocity, stance, orientation, selected item and action tick from the existing snapshot. Derive normalized phase from elapsed ticks and blend small corrections. No bone replication or extra packets.

## Performance budget

Reserve **0.60 ms** main-thread time per frame, **96 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Original FBXs and authored clips. Blender remains an external GPL tool. Unity Playables is built in. Animation Rigging requires explicit package approval. Keep raw legacy clips excluded. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [local] **[ANIM1](../backlog/ANIM1.md)** · Record front, side and rear views of a loop over flat ground and stairs. No duplicated accessories, unmapped required bones or planted foot sliding over 5 cm.
- [local] **[ANIM2](../backlog/ANIM2.md)** · Inspect transitions while running and turning in both views. The supporting hand stays within 3 cm of its marked target on the reference pose.
- [CI] **[ANIM3](../backlog/ANIM3.md)** · After a missed snapshot the next valid action resumes within one simulation tick of its expected phase and the packet contains zero bone transforms.

## Risks

The two-finger rig and separate hat may cause visible overlap during turns.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0007](../adr/0007-animation-pipeline.md), [ADR-0006](../adr/0006-architecture-and-di.md)

## Assumptions

The original fighter is the reference silhouette.

## Open Questions

Can the existing avatar map cleanly without editing its source?

## Confidence

Medium pending import and retargeting tests.
