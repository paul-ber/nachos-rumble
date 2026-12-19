# 14 · Practice range and the plaza

**Size M** · Level design · [ADR-0011](../adr/0011-content-generation-3d-and-2d.md), [ADR-0007](../adr/0007-animation-pipeline.md)

## Player-experience goal

Friends find one another quickly at two players and still have room at eight.

## Approach and rejected alternatives

Generate a small range with numbered distance markers, stairs, doorways, material strips and repeatable corner tests. Build Plaza Limón with a central fountain, a shaded arcade and an outer market loop. Distinguish routes by silhouette and signs. Keep spawn alcoves off the central axis. A monolithic imported scene makes sightline changes and collision review too expensive.

Agents author modular Blender meshes, validate the kit, place blocks from JSON and bake collisions, lighting and navigation through editor tooling. Use MCP for console checks and repeatable viewpoints. ProBuilder is optional and conditional on approval. Paul reviews three points in the editor, first scale and traversal, then sightlines and spawn fairness, finally light, colors and feel.

## Data structures and tunables

Layout records stable module IDs, grid transform, variant seed, connectors, spawn masks and surface tags. Reject missing connectors, nonuniform collision scale and unreachable markers. Validate walkable connectivity in O(nodes + edges). Batch by shared palette. Budget includes fighter body rendering, shadows, scenery and environment effects.

## Network implications

Host selects layout ID and content hash. Peers load identical baked data and acknowledge ready. Static geometry costs no per-tick bandwidth. Keep hazards out until their state has a replication budget.

## Performance budget

Reserve **0.12 ms** main-thread time per frame, **400 MiB** resident memory and **180 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Original kit or individually approved CC0 props. Blender GPL stays external. No legacy environment package. Use editor-generated assets and manifest every binary. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [local] **[MAP1](../backlog/MAP1.md)** · Regenerate twice with stable IDs. Reject disconnected layouts. Walk stairs, both corner fixtures and the material strip in both views.
- [local] **[MAP2](../backlog/MAP2.md)** · Verify at least eight reachable spawn markers, three connected routes, no exposed opposing initial spawns and an owner walkthrough of scale and sightlines.
- [playtest] **[MAP3](../backlog/MAP3.md)** · Capture two- and eight-player sessions. Median time to first encounter stays below 15 seconds and fewer than 10% of respawns end in elimination within two seconds. Record owner look review.

## Risks

At two players a long loop can turn into a search. At eight, poorly screened spawns can create repeated losses.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0011](../adr/0011-content-generation-3d-and-2d.md), [ADR-0007](../adr/0007-animation-pipeline.md)

## Assumptions

One practice range and one compact arena establish the first kit.

## Open Questions

Which landmark do players naturally use for callouts?

## Confidence

Medium until an overhead review and movement traces from both group sizes exist.
