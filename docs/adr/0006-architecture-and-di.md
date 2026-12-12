# ADR-0006: Core Architecture, Dependency Injection, and Async/Event Primitives

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

Nachos Rumble 2 is an agent-built, cross-desktop (Windows, macOS, Linux) multiplayer shooter targeting Unity 6 LTS (`6000.7.0f1`, released December 9, 2026, with two years of standard support following `6000.3` LTS) using URP and C#. The project operates under a permanent €0 budget in a public GitHub monorepo and follows code-first Unity rules: minimal scenes, code-generated prefabs and scenes, ScriptableObject/JSON tunables, assembly definitions (`.asmdef`) everywhere, and a strict boundary between plain-C# gameplay simulation and Unity presentation.

Because coding agents will author, refactor, and test most gameplay systems, the foundational architecture must prioritize fast headless unit testing, clean text-diffable C# code, deterministic fixed-tick simulation, zero per-frame GC allocations in hot paths, and compatibility with standard GameObject-based multiplayer netcode.

## Decision Criteria

1. **Permanent €0 cost & permissive licensing:** MIT, Apache-2.0, BSD, or Zlib preferred; valid for commercial use in the EU (France) with zero royalties or revenue caps.
2. **Public-repo redistribution safety:** Must install cleanly via Unity Package Manager (UPM) or vendored permissive source without proprietary binaries or EULA restrictions.
3. **Code-first & agent-friendliness:** Plain C# files with low boilerplate, explicit dependencies, strict `.asmdef` boundaries, and headless testability outside the Unity Editor.
4. **Runtime performance:** Zero per-frame GC allocations on gameplay and HUD hot paths; predictable 120–240 Hz client rendering and fixed-tick server simulation.
5. **Unity 6.7 LTS compatibility & WebGL readiness:** Verified support for Unity 6 (`6000.3`–`6000.7`) without blocking a future WebGL build.

## Options Evaluated

### Part A: Core Gameplay Architecture

#### 1. GameObjects + Plain-C# Simulation Core (with Optional Jobs/Burst)
- **License & Cost:** Unity Engine (Unity Personal €0 under Unity's revenue threshold) + pure C# project code.
- **EU Validity & Public-Repo Redistribution:** Fully compliant; project code is pure C# in the public repo.
- **WebGL Impact:** Fully compatible; plain C# runs on WebGL IL2CPP, and optional Jobs/Burst paths can fall back to single-threaded execution on WebGL.
- **Pros:**
  - Clean separation: simulation assemblies have zero `UnityEngine` references and run in fast headless unit tests.
  - Direct compatibility with GameObject-oriented netcode, URP rendering, physics, animation, and UI Toolkit without entity-baking friction.
  - Unity 6.7 LTS's "ECS for All" model (where every GameObject is also an entity) allows targeted Burst/Jobs or selective ECS optimization later without rewriting the game ([Unity 6.7 LTS announcement](https://discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329)).
- **Cons:**
  - Lower theoretical ceiling for thousands of simultaneous simulated actors compared to pure DOTS (not a bottleneck for a 2–16 player/bot arena shooter).
  - Requires team discipline (enforced via `.asmdef` references) to prevent `MonoBehaviour` coupling from leaking into simulation code.

#### 2. Full Unity DOTS / Entities (`com.unity.entities` + Netcode for Entities)
- **License & Cost:** Unity Companion License / Core Editor packages (Entities, Collections, Mathematics, and Entities Graphics became Core packages shipped with the Editor in Unity 6.4) ([Unity 6.4 release post](https://discussions.unity.com/t/unity-6-4-is-now-available/1713245)); Netcode for Entities `7.0.0` remains an independent package ([Unity 6.7 upgrade guide](https://docs.unity.com/en-us/engine/6000.7/manual/upgrade-guides/upgrade-guide-unity67)).
- **EU Validity & Public-Repo Redistribution:** €0 via UPM/Core packages; no binary vendoring needed.
- **WebGL Impact:** Weak fit for WebGL because Burst multi-threading and DOTS memory/threading assumptions degrade significantly on single-threaded WebAssembly targets.
- **Pros:**
  - Maximum cache locality and Burst-compiled throughput for massive entity counts.
  - Native integration with Netcode for Entities prediction/rollback if building a pure-DOTS game.
- **Cons:**
  - High boilerplate (authoring components, bakers, unmanaged buffers, `ISystem` structs) slows agent iteration and hurts readability.
  - Netcode for Entities `7.0.0` introduced breaking API renames (`World` to `NetcodeWorld`, `NetCode` to `Netcode`) and remains coupled to Unity's ECS runtime, making Unity-free plain-C# simulation tests much harder ([Unity 6.7 upgrade guide](https://docs.unity.com/en-us/engine/6000.7/manual/upgrade-guides/upgrade-guide-unity67)).
  - Ongoing CoreCLR and EntityId integration work means ECS workflows are still evolving across Unity 6 updates ([Unity March 2026 ECS status update](https://discussions.unity.com/t/coreclr-scripting-and-ecs-status-update-march-2026/1711852)).

---

### Part B: Dependency Injection

#### 1. VContainer (`v1.19.0`) with Optional Roslyn Source Generator
- **License & Cost:** MIT, €0 permanently ([VContainer repository](https://github.com/hadashiA/VContainer)).
- **EU Validity & Public-Repo Redistribution:** Commercial EU use permitted; installed via UPM Git URL or OpenUPM (no proprietary binaries).
- **WebGL Impact:** Fully compatible; source generation eliminates runtime reflection and works cleanly with IL2CPP/WebGL.
- **Pros:**
  - Actively maintained with Unity 6.2+ deprecation and source-generator fixes through `v1.19.0` ([VContainer releases](https://github.com/hadashiA/VContainer/releases)).
  - Optional Roslyn Source Generator avoids runtime reflection and minimizes GC allocations during object graph construction.
  - Supports pure C# constructor injection so simulation classes remain completely unaware of VContainer; only thin `LifetimeScope` composition roots reference it.
- **Cons:**
  - Adds a third-party UPM package and Roslyn analyzer/generator to the Unity build pipeline.
  - Requires care with IL2CPP code stripping if source generation is disabled.

#### 2. Manual Composition Root (Pure C# Constructor Injection + Scene Bootstrapper)
- **License & Cost:** Project-owned code, €0 permanently.
- **EU Validity & Public-Repo Redistribution:** Zero external dependencies.
- **WebGL Impact:** Zero overhead; 100% IL2CPP and WebGL safe.
- **Pros:**
  - Zero reflection, zero runtime container overhead, zero magic, and trivial stack traces for agents and humans.
  - Compile-time verification of every wiring change.
- **Cons:**
  - Wiring boilerplate grows across multiple scenes (Bootstrap, Menu, Match/Arena) and lifetime scopes (App, Session, Match, Player), requiring manual `IDisposable` lifecycle management.

#### 3. Reflex (`v14.4.0`)
- **License & Cost:** MIT, €0 permanently ([Reflex repository](https://github.com/gustavopsantos/reflex)).
- **EU Validity & Public-Repo Redistribution:** Commercial EU use permitted; UPM Git URL installation.
- **WebGL Impact:** Compatible with IL2CPP/WebGL.
- **Pros:**
  - Lightweight, fast, and actively updated for Unity 6 (including `v14.3.1` fixes for Unity 6.5+ deprecated APIs) ([Reflex releases](https://github.com/gustavopsantos/reflex/releases)).
- **Cons:**
  - Smaller ecosystem and fewer Unity lifecycle conveniences (e.g., `IStartable`/`ITickable` entry points and source-generated factories) than VContainer.

#### 4. Extenject / Zenject (`v9.2.1` / `v9.3.1-pre`)
- **License & Cost:** MIT, €0 permanently ([Extenject releases](https://github.com/Mathijs-Bakker/Extenject/releases)).
- **EU Validity & Public-Repo Redistribution:** Permissive license, but maintenance is effectively stagnant.
- **WebGL Impact:** Heavy runtime reflection and larger allocation/startup cost on IL2CPP/WebGL.
- **Pros:**
  - Familiar feature set for legacy Unity projects.
- **Cons:**
  - No explicit Unity 6 support in release notes (latest non-prerelease `9.2.1` and prerelease `9.3.1` target Unity 2020.3-era workflows) ([Extenject release notes](https://github.com/Mathijs-Bakker/Extenject/blob/master/Documentation/ReleaseNotes.md)).
  - Heavier reflection footprint and higher GC overhead than VContainer or Reflex.

---

### Part C: Async & Event Primitives

#### 1. Async: UniTask (`v2.5.11`) + Unity 6 Built-in `Awaitable`
- **License & Cost:** UniTask is MIT, €0 permanently ([UniTask repository](https://github.com/Cysharp/UniTask)); `Awaitable` is built into Unity 6.
- **EU Validity & Public-Repo Redistribution:** Fully compliant; UniTask installs via UPM Git URL.
- **WebGL Impact:** Both run on Unity's single-threaded PlayerLoop and work cleanly on WebGL (avoid `ThreadPool` continuations).
- **Comparison:** Unity 6's `Awaitable` covers basic coroutine-style async/await with zero external packages, whereas UniTask (`v2.5.11`, updated for Unity 6.2+ deprecations) adds allocation-free struct tasks, `UniTask.WhenAll` / `WhenAny`, fine-grained `PlayerLoopTiming`, cancellation timeouts, and `IUniTaskAsyncEnumerable` ([UniTask releases](https://github.com/Cysharp/UniTask/releases), [UniTask vs Awaitable](https://github.com/Cysharp/UniTask#vs-awaitable)).
- **Critical Boundary:** Fixed-tick gameplay simulation must remain strictly **synchronous**; async/await is restricted to networking/lobby handshakes, asset/scene loading, UI transitions, and timers outside the simulation step.

#### 2. Events: Custom Typed `readonly struct` In-Process Event Bus / Ring Buffer vs R3 vs MessagePipe
- **Custom Plain-C# Typed Event Bus / Fixed-Capacity Ring Buffer (Recommended for Simulation):**
  - **License & Cost:** Project code, €0 permanently.
  - **Pros:** Zero GC allocations per frame, deterministic dispatch order, zero external dependencies, 100% unit-testable in plain C#, and trivially readable by agents.
  - **Cons:** Must be maintained in-house (~150–250 lines of clean C#).
- **R3 (`com.cysharp.r3`, MIT):**
  - **License & Cost:** MIT, €0 permanently ([R3 Unity package manifest](https://github.com/Cysharp/R3/blob/main/src/R3.Unity/Assets/R3.Unity/package.json), [R3 license](https://github.com/Cysharp/R3/blob/main/LICENSE)).
  - **Pros:** Modern reactive primitives (`ReactiveProperty<T>`, `Observable<T>`) for UI/HUD presentation binding without legacy UniRx overhead.
  - **Cons:** Adds reactive operator complexity if overused inside gameplay logic; minimum declared Unity version is 2021.3 without an explicit Unity 6.7 certification badge in the manifest.
- **MessagePipe (MIT):**
  - **License & Cost:** MIT, €0 permanently ([MessagePipe repository](https://github.com/Cysharp/MessagePipe)).
  - **Pros:** Claims zero allocation per publish and integrates with VContainer.
  - **Cons:** IL2CPP lacks open-generic support and requires manual type registration; open compatibility issues exist for obsolete APIs in Unity 6.5+ ([MessagePipe Unity 6.5 issue](https://github.com/Cysharp/MessagePipe/issues/153)).

## Comparison Table

| Layer | Option | License & Cost | Public Repo Safe | WebGL Safe | Agent & Test Ergonomics | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Core Arch | GameObjects + Plain-C# Sim Core | Unity Personal + C# (€0) | Yes | Yes | High (headless C# tests) | **Recommended** |
| Core Arch | Full DOTS / Entities + Netcode for Entities | Unity Core / Companion (€0) | Yes | Poor | Low (high boilerplate) | Rejected |
| DI | VContainer `v1.19.0` (SourceGen) | MIT (€0) | Yes (UPM) | Yes | High (pure C# ctors) | **Recommended** |
| DI | Manual Composition Root | Project C# (€0) | Yes | Yes | High (more manual wiring) | Fallback |
| DI | Reflex `v14.4.0` | MIT (€0) | Yes (UPM) | Yes | Medium-High | Runner-up |
| DI | Extenject `v9.2.1` | MIT (€0) | Yes | Fair | Low (stale Unity 6 support) | Rejected |
| Async | Synchronous Sim + UniTask `v2.5.11` | MIT (€0) | Yes (UPM) | Yes | High | **Recommended** |
| Async | Unity 6 `Awaitable` only | Built-in (€0) | Yes | Yes | Medium (missing combinators) | Secondary |
| Events | Custom `readonly struct` Bus / Ring Buffer | Project C# (€0) | Yes | Yes | Very High (0 alloc, deterministic) | **Recommended** |
| Events | R3 | MIT (€0) | Yes (UPM) | Yes | Medium (good for UI state) | Optional UI-only |
| Events | MessagePipe | MIT (€0) | Yes (UPM) | Fair (IL2CPP) | Low (manual reg, 6.5+ API issue) | Rejected |

## Recommendation

Adopt **GameObjects + a Plain-C# Simulation Core** wired by **VContainer `v1.19.0` (MIT, Source Generator enabled)**, with **synchronous fixed-tick simulation**, **UniTask `v2.5.11` (MIT)** for non-simulation async workflows, and a **custom zero-allocation `readonly struct` in-process Event Bus / fixed-capacity ring buffer** for gameplay events.

Key implementation rules:
1. **Strict `.asmdef` isolation:** Place gameplay simulation, weapon math, match rules, and bot decision logic in pure-C# assemblies with zero `UnityEngine` and zero `VContainer` references. Use standard C# constructor injection so the simulation layer can be tested headlessly and detached from VContainer at any time.
2. **Thin Composition Roots:** Keep VContainer `LifetimeScope` classes confined to dedicated bootstrap/composition assemblies (Root scope for app services, Match scope for per-match systems). Enable VContainer's Roslyn Source Generator to eliminate runtime reflection.
3. **Zero-alloc hot paths:** Never allocate delegates, closures, boxed structs, or `Task` objects inside fixed simulation ticks or per-frame presentation loops. Use the custom struct ring-buffer Event Bus for gameplay events (shots, hits, kills, round transitions) drained deterministically each tick.
4. **Scoped async usage:** Use UniTask (`CancellationToken` propagated from object/scope lifetime) for scene/addressable loading, lobby/network handshakes, and UI transitions. Reserve Jobs/Burst (or Unity 6.7 hybrid ECS) strictly for profiled CPU hotspots.

## Consequences & Risks

- **Positive:** Fast headless unit tests for core shooter mechanics; low cognitive load for coding agents; zero €0/licensing risk; clean WebGL compatibility; easy fallback to a manual Composition Root because simulation classes never reference VContainer.
- **Risks & Mitigations:**
  - *VContainer Source Generator friction on Unity 6.7 updates:* Pin exact UPM tag (`v1.19.0`) and verify compilation in Unity CI; if a future Unity 6.7 patch breaks the generator, VContainer can fall back to standard registration or be replaced with a manual Composition Root without touching simulation assemblies.
  - *Event Bus misuse:* Enforce `where TEvent : unmanaged` (or `readonly struct` without reference fields) on hot-path events to prevent hidden heap references or boxing.
  - *Accidental `UnityEngine` leakage:* Enforce assembly boundaries in `.asmdef` files and CI checks so simulation assemblies fail to compile if any Unity namespace is referenced.

## Sources

- [Unity 6.7 LTS Release Announcement](https://unity.com/blog/unity-6.7-lts-is-now-available)
- [Unity 6.7 LTS Forum Announcement ("ECS for All")](https://discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329)
- [Unity 6.4 Release Post (Entities Core Packages)](https://discussions.unity.com/t/unity-6-4-is-now-available/1713245)
- [Unity 6.7 Upgrade Guide (Netcode for Entities 7.0.0)](https://docs.unity.com/en-us/engine/6000.7/manual/upgrade-guides/upgrade-guide-unity67)
- [Unity CoreCLR & ECS Status Update (March 2026)](https://discussions.unity.com/t/coreclr-scripting-and-ecs-status-update-march-2026/1711852)
- [VContainer GitHub Repository](https://github.com/hadashiA/VContainer)
- [VContainer Releases (`v1.19.0`)](https://github.com/hadashiA/VContainer/releases)
- [Reflex GitHub Repository & Releases (`v14.4.0`)](https://github.com/gustavopsantos/reflex/releases)
- [Extenject Releases & Release Notes](https://github.com/Mathijs-Bakker/Extenject/releases)
- [UniTask GitHub Repository & Releases (`v2.5.11`)](https://github.com/Cysharp/UniTask/releases)
- [R3 Unity Package Manifest & License](https://github.com/Cysharp/R3/blob/main/src/R3.Unity/Assets/R3.Unity/package.json)
- [MessagePipe GitHub Repository](https://github.com/Cysharp/MessagePipe)
- [MessagePipe Unity 6.5 Compatibility Issue](https://github.com/Cysharp/MessagePipe/issues/153)

## Assumptions

- Match player + bot counts stay in the 2–16 range, well within GameObject + plain-C# simulation performance envelopes.
- Unity 6.7 LTS (`6000.7.0f1`) is the target editor version for the project.
- Multiplayer netcode (decided in a separate ADR) uses a GameObject/C#-compatible stack rather than Netcode for Entities.

## Open Questions

- Should we adopt R3 later specifically for UI Toolkit view-model state bindings, or keep UI updates driven directly by our lightweight struct Event Bus and Unity 6.7 runtime data binding?
- Does VContainer `v1.19.0`'s Roslyn Source Generator compile cleanly without warnings on `6000.7.0f1` on both macOS Apple Silicon and Linux GameCI runners? (Verify during bootstrap vertical slice.)

## Confidence

**High (90%)** — Versions, licenses, Unity 6.7 LTS release facts, and compatibility signals are verified against primary sources as of December 12, 2026. Only the live `6000.7.0f1` + VContainer `v1.19.0` Source Generator smoke test remains pending editor execution.
