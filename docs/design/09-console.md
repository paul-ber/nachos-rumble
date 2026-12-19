# 09 · Developer console

**Size M** · Developer experience · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0010](../adr/0010-runtime-ui-toolkit.md)

## Player-experience goal

Developers can reproduce an odd round quickly while friends can inspect safe settings.

## Approach and rejected alternatives

Generate an allowlisted registry and Markdown command list from typed attributes in an editor step. Avoid runtime reflection and arbitrary script evaluation. Provide a UI Toolkit overlay, token completion, argument hints, searchable output, history, binds and an autoexec file restricted to saved local preferences. Trap gameplay input while open.

## Data structures and tunables

CommandSpec has name, typed arguments, help, owner level and cheat, server and saved flags. Hash lookup is constant on average. Keep 128 history entries and 512 output lines. Proposed commands include help, fps, bind, volume and sensitivity. Test-only commands include god, noclip, give, spawn_bots and timescale.

## Network implications

Guest, host and developer scopes are distinct. A private development host owns sv_cheats, default off every session. Server rechecks each privileged request. Never persist privilege. Exclude test commands from release registries. Only accepted state changes use existing snapshots.

## Performance budget

Reserve **0.01 ms** main-thread time per frame, **4 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Project editor code and Unity UI Toolkit. No runtime console dependency or service. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[CON1](../backlog/CON1.md)** · A duplicate name fails generation. The sorted Markdown list matches the build-specific registry and has argument help for every entry.
- [local] **[CON2](../backlog/CON2.md)** · Complete a command, recall it, rebind a key and restart with a malformed autoexec line. Valid saved values survive and gameplay input pauses while typing.
- [CI] **[CON3](../backlog/CON3.md)** · Verify guest, host and developer permissions with sv_cheats off and on. Rematch resets it. Release builds contain none of the five test commands.
- [CI] **[CON4](../backlog/CON4.md)** · A development host can fill the remaining slots once. Excess requests leave the count at eight and guests cannot change it.

## Risks

A stale autoexec may refer to a removed variable. Report its line number and continue with valid entries.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0006](../adr/0006-architecture-and-di.md), [ADR-0010](../adr/0010-runtime-ui-toolkit.md)

## Assumptions

The console defaults to closed.

## Open Questions

Should the console be hidden by default on handheld displays?

## Confidence

High for the registry and bounded history. Focus behavior needs a controller check.
