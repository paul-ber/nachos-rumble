# ADR-0009: Server-Authoritative NPC Bot AI Architecture

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

Nachos Rumble 2 requires 2–16 responsive, fun, and believable NPC bots for solo practice, backfill in partially filled lobbies, and automated multiplayer stress testing. In a server-authoritative shooter, bots must run exclusively on the server (or host) and submit the exact same input command stream as human players so weapon ballistics, movement physics, hit registration, and anti-cheat invariants remain identical for humans and bots.

Because the project is agent-built and code-first, bot decision logic must live in a plain-C# assembly that can be unit-tested headlessly without launching the Unity Editor, run with zero per-tick GC allocations, and support data-driven difficulty profiles (JSON / `ScriptableObject`) that tune reaction time, aim error, and tactical aggression.

## Decision Criteria

1. **Permanent €0 cost & permissive licensing:** Free permanently, EU commercial safe, no proprietary Asset Store runtime dependencies that complicate public-repo redistribution.
2. **Server-side-only execution & input parity:** Bots execute strictly on the server/host and drive the same movement/shooting input struct as human clients.
3. **Plain-C# headless testability:** Decision logic, utility scoring, perception filtering, and aim-error math must compile and run in `.NET` unit tests with zero `UnityEngine` dependency.
4. **Zero-alloc tick loop & predictable CPU budget:** Must comfortably sustain 16 active bots within a 1–2 ms total server CPU budget per tick via staggered updates and AI LOD.
5. **Shooter-grade feel:** Natural target switching, cover/pickup prioritization, flanking, human-like aim error, and data-driven difficulty tiers.
6. **WebGL impact:** Must not block a potential future WebGL build (for local/offline bot practice).

## Options Evaluated

### Part A: Navigation Layer

#### Unity AI Navigation (`com.unity.ai.navigation`, `v2.0.16` for Unity 6.7 LTS)
- **License & Cost:** **Unity Companion License** (not MIT, unlike the deprecated legacy `NavMeshComponents` repo); €0 permanently for Unity projects, commercial EU use permitted, installed via UPM manifest without vendoring binaries ([Unity 6.7 AI Navigation package](https://docs.unity.com/zh-cn/engine/6000.7/manual/packages-list/packages-all/pack-safe/com-unity-ai-navigation), [Legacy NavMeshComponents deprecation](https://github.com/Unity-Technologies/NavMeshComponents)).
- **WebGL Impact:** Supported in Unity builds (runtime and baked NavMesh queries work single-threaded on WebGL).
- **Dedicated Server Caveat:** Unity documents both dedicated-server builds and runtime `NavMeshSurface` baking/querying, but does not publish an explicit certification statement specifically guaranteeing `NavMeshSurface` in headless dedicated servers ([Unity Dedicated Server docs](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.dedicated-server.html), [Unity AI Navigation docs](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.ai.navigation.html)). We will pre-bake NavMesh data during map build/export and validate headless Linux server queries early.
- **Boundary Rule:** Wrap `NavMesh.CalculatePath` and `NavMesh.SamplePosition` behind a pure-C# `INavigationService` interface so bot AI assemblies never import `UnityEngine.AI`.

---

### Part B: Bot Decision Architecture & Implementation

#### 1. Custom Plain-C# Hybrid Utility AI + Lightweight FSM/BT (Recommended)
- **License & Cost:** Project-owned C# code, €0 permanently.
- **Public-Repo Redistribution & WebGL:** 100% safe and WebGL-compatible (pure C#, zero native dependencies).
- **How it works:**
  - **Utility Scorer (Strategic/Tactical Intent):** Scores candidate intents (`EngageTarget`, `TakeCover`, `RetreatHeal`, `SeekPickup`, `CaptureObjective`, `Patrol`) using normalized response curves (health, ammo, distance, line-of-sight, objective urgency) with hysteresis/inertia to prevent thrashing.
  - **Lightweight FSM / Mini-BT (Action Execution):** Executes the winning intent cleanly (strafe + burst fire, reload behind cover, navigate waypoint, sprint to health pack) with explicit enter/tick/exit hooks.
- **Pros:**
  - Ideally suited to fast-paced arena shooters where priorities shift continuously (low HP vs exposed enemy vs nearby pickup).
  - Tiny codebase (~500–800 lines of plain C#), zero external dependencies, zero per-tick allocations (fixed-size struct scratchpads), and 100% deterministic unit testing.
  - Coding agents can inspect, debug, and tune scoring curves and difficulty JSON profiles directly without fighting a visual graph editor.
- **Cons:**
  - No out-of-the-box visual node editor (mitigated by a lightweight runtime debug overlay / gizmo / dev-console inspector showing top utility scores and active state).

#### 2. Pure Behavior Tree (e.g., Fluid Behavior Tree — MIT)
- **License & Cost:** Fluid Behavior Tree is **MIT**, €0 permanently, UPM-installable ([Fluid Behavior Tree repository](https://github.com/ashblue/fluid-behavior-tree)).
- **Public-Repo Redistribution & WebGL:** Fully safe and WebGL-compatible.
- **Pros:**
  - Clean C# builder pattern, reusable subtrees, and a built-in runtime visualizer.
  - Great for deterministic scripted sequences (boss phases, patrol routines).
- **Cons:**
  - Pure priority selectors become brittle and hard to tune in arena shooters when multiple competing needs (ammo, health, cover, objective, flanking) must be weighed continuously.
  - Fluid Behavior Tree is coupled to Unity packaging/runtime conventions rather than a pure `net8.0`/plain-C# simulation assembly.

#### 3. GOAP (e.g., CrashKonijn GOAP — Apache-2.0 on GitHub / Asset Store EULA)
- **License & Cost:** GitHub repository is **Apache-2.0** ([CrashKonijn GOAP repository](https://github.com/crashkonijn/GOAP), [LICENSE](https://github.com/crashkonijn/GOAP/blob/master/LICENSE)); note that the Unity Asset Store listing uses the Standard Unity Asset Store EULA, so only the GitHub/UPM Apache-2.0 distribution would be eligible ([Asset Store listing](https://assetstore.unity.com/packages/tools/behavior-ai/goap-252687)).
- **Public-Repo Redistribution & WebGL:** Apache-2.0 GitHub source is safe, though Job System reliance reduces WebGL efficiency.
- **Pros:**
  - Emergent multi-step planning for simulation-heavy games (resource gathering, survival, immersive sims).
- **Cons:**
  - Over-engineered for twitch arena shooter bots where plans rarely exceed 1–2 steps and invalidate every 200 ms when an opponent peeks.
  - Harder to debug why a bot chose a strange plan, and coupled to Unity's Job System rather than plain-C# headless tests.

#### 4. HTN — Hierarchical Task Network (e.g., Fluid HTN — MIT)
- **License & Cost:** **MIT**, €0 permanently ([Fluid HTN repository](https://github.com/ptrefall/fluid-hierarchical-task-network)).
- **Public-Repo Redistribution & WebGL:** Fully safe and WebGL-compatible.
- **Pros:**
  - Pure C# friendly, expressive task decomposition for coordinated squad tactics.
- **Cons:**
  - Higher domain-modeling overhead (world-state copies, preconditions, effects, decomposition planners) than a Utility + FSM hybrid for 2–16 arena shooter bots.

## Comparison Table

| Option | License & Cost | Plain-C# Testable | Zero-Alloc Control | Shooter Tactical Fluidity | Agent Maintainability | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Custom Hybrid Utility + FSM/BT | Project C# (€0) | Yes (100%) | Full (struct buffers) | Very High | Very High | **Recommended** |
| Pure BT (Fluid Behavior Tree) | MIT (€0) | Partial (Unity pkg) | Moderate | Medium (selector thrash) | High | Rejected |
| GOAP (CrashKonijn GitHub) | Apache-2.0 (€0) | Low (Unity Jobs) | High (Jobs) | Low-Medium (plan churn) | Low | Rejected |
| HTN (Fluid HTN) | MIT (€0) | Yes | Moderate | Medium-High | Medium | Rejected |

## Recommendation

Build a **custom, zero-allocation, plain-C# Hybrid Utility AI + Lightweight FSM** inside a Unity-independent assembly (`NachosRumble.AI.Simulation`), paired with **Unity AI Navigation (`com.unity.ai.navigation` `v2.0.16`)** accessed strictly through an `INavigationService` adapter on the server.

Core architectural design:
1. **Server-side-only execution:** Clients never instantiate bot controllers. On the server, each bot produces the same `PlayerInputCmd` struct (move vector, look yaw/pitch, fire, reload, jump, crouch) consumed by the authoritative player controller.
2. **Staggered tick loop & AI LOD (2–16 bots within 1–2 ms):**
   - **High LOD (in combat / close to players):** Tactical utility re-evaluation at 5–10 Hz (staggered round-robin across ticks so at most 2–3 bots score per server tick), aim/steering updates at 20–30 Hz, and budgeted line-of-sight raycasts (capped per tick).
   - **Low LOD (distant / no line-of-sight):** Utility re-evaluation at 2 Hz, simplified path following, and throttled perception checks.
   - **Zero allocations:** Pre-allocated per-bot `BotBlackboard` and fixed-size candidate arrays; no LINQ, no closures, no `List<T>` resizing in the tick loop.
3. **Human-like aim & combat feel:** Model aim with an angular spring/slew-rate cap, reaction-time latency buffer (target must be visible for `reactionMs` before firing), target-velocity lead error, dynamic spread/recoil recovery, and burst-fire discipline rather than instant raycast snap-aim.
4. **Data-driven difficulty profiles:** Store `BotDifficultyProfile` assets as versioned JSON (with optional `ScriptableObject` wrapper for Inspector preview) defining reaction time, angular tracking speed, aim error cone, burst length, cover weight, and objective weight across tiers (e.g., `Casual`, `Standard`, `Veteran`).
5. **Deterministic headless testing:** Unit-test utility scoring, hysteresis, aim-error convergence, and state transitions in plain C# using mock `INavigationService` and `IPerceptionService` stubs.

## Consequences & Risks

- **Positive:** Zero licensing or redistribution friction; 100% unit-testable bot brain without Unity; deterministic server-side parity with human players; tiny footprint easy for coding agents to extend and balance; WebGL remains unblocked.
- **Risks & Mitigations:**
  - *Headless dedicated-server NavMesh behavior:* Because Unity does not explicitly certify `NavMeshSurface` for headless servers in package docs, bake static NavMesh data at build time and add an early headless Linux server integration test that verifies `NavMesh.CalculatePath` on a sample arena.
  - *Utility score thrashing:* Enforce minimum state commitment timers and an inertia bonus for the currently active intent so bots do not oscillate between cover and combat every tick.
  - *Bot predictability or "aimbot" frustration:* Add a headless soak test and in-game debug HUD overlay (accessible via dev console) displaying active bot intent, utility scores, and target aim offset so tuning is evidence-driven.

## Sources

- [Unity 6.7 AI Navigation Package (`com.unity.ai.navigation` `2.0.16`)](https://docs.unity.com/zh-cn/engine/6000.7/manual/packages-list/packages-all/pack-safe/com-unity-ai-navigation)
- [Unity AI Navigation Manual](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.ai.navigation.html)
- [Unity Dedicated Server Package Documentation](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.dedicated-server.html)
- [Legacy Unity NavMeshComponents Deprecation Notice](https://github.com/Unity-Technologies/NavMeshComponents)
- [Fluid Behavior Tree GitHub Repository (MIT)](https://github.com/ashblue/fluid-behavior-tree)
- [Fluid HTN GitHub Repository (MIT)](https://github.com/ptrefall/fluid-hierarchical-task-network)
- [CrashKonijn GOAP GitHub Repository (Apache-2.0)](https://github.com/crashkonijn/GOAP)
- [CrashKonijn GOAP Unity Asset Store Listing (Standard EULA)](https://assetstore.unity.com/packages/tools/behavior-ai/goap-252687)

## Assumptions

- Arena maps are mostly static geometry with occasional dynamic obstacles (doors, destructible cover) handled by `NavMeshObstacle` carving or off-mesh links.
- Bot count is capped at 16 active bots per match.

## Open Questions

- Should bot perception share the server's standard physics raycast layer mask (batched via `RaycastCommand` if needed), or use a simplified visibility grid for low-LOD bots?
- Do we need NavMesh runtime rebaking for procedurally generated arenas, or will all arenas ship with pre-baked NavMesh assets?

## Confidence

**High (90%)** — Package versions, licenses, and architectural tradeoffs are verified. The only remaining technical check is verifying `com.unity.ai.navigation` `2.0.16` path queries in a headless Linux dedicated-server build during the first vertical slice.
