# 01 · Architecture and simulation

**Size L** · Architecture · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md)

## Player-experience goal

Changing frame rate or starting a rematch should never change who wins.

## Approach and rejected alternatives

Start with one generated Bootstrap scene. The composition root builds match-scoped services and disposes subscriptions and pools when the lobby resumes. Use constructor injection in Core. VContainer and UniTask remain options for the Unity boundary if approved. Scene searches and persistent singletons make isolated rematch tests harder. Defer ECS until a profile identifies a hot loop.

**Dependency direction** · Core has no engine references. Simulation consumes Core interfaces. Net, Presentation and Unity adapters consume Simulation. Bootstrap alone knows concrete adapters. Editor and test assemblies cannot leak into the player.

Run the simulation at 60 Hz. Drain inputs in slot order, move, resolve actions, score, advance the round, then publish the snapshot. Render between snapshots at display rate. Limit catch-up to four ticks per frame, preserve debt and report sustained overload. Never change the step length mid-match.

## Data structures and tunables

Bake ScriptableObject catalogs into immutable arrays keyed by stable IDs. Reject duplicate IDs and hash the resulting catalog. Eight dense player slots use generation counters. A 256-entry typed event ring carries tick, sequence, actor and payload. On cosmetic overflow drop oldest and count it. Rebuild critical UI state from snapshots. Prewarm pools on load. Reconsider Jobs or Burst only after a measured win including scheduling costs.

## Network implications

The listen server owns simulation. Local prediction reuses the movement step. Presentation consumes events once per tick and sequence even during replay. The core adds no standalone wire messages.

## Performance budget

Reserve **0.30 ms** main-thread time per frame, **32 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Project C# and engine APIs. Candidate VContainer and UniTask are MIT per ADR-0006. Retain notices if approved. No hosted component. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [local] **[BOOT1](../backlog/BOOT1.md)** · Generate twice, verify stable GUIDs and one enabled scene, then pass strict lint, compile, both test modes and an MCP console, Play mode and screenshot check.
- [CI] **[CORE1](../backlog/CORE1.md)** · An assembly dependency test rejects an engine reference in Core and cycles between adapters. All owned assemblies compile with warnings treated as errors.
- [CI] **[CORE2](../backlog/CORE2.md)** · Run an identical 600-tick command trace at 60, 120 and 240 render FPS. Final scores, tick count and event order agree. An injected hitch preserves tick debt.
- [CI] **[CORE3](../backlog/CORE3.md)** · After 50 rematches listener and pool counts return to baseline. Forced cosmetic overflow increments a counter without losing a score.
- [CI] **[CORE4](../backlog/CORE4.md)** · Changing authoring order leaves the content hash unchanged. Duplicated stable IDs fail the bake.

## Risks

An overlooked static subscription can duplicate every event after a rematch. Track live listeners alongside pool counts.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md)

## Assumptions

A single match lives in one process at a time.

## Open Questions

Does a four-tick recovery cap protect responsiveness on the slowest host?

## Confidence

High for assembly boundaries. Tick cost still needs a player trace.
