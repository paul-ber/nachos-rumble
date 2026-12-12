# Red Team / Adversarial Review — Phase 0 & Phase 1 Deliverables (Pre-Gate 1)

> Historical scope review. Paul subsequently requested both views and a larger roster for M1. The [revised vision](../00-intent/vision.md) supersedes the camera and weapon cuts below.

**Date:** 2026-12-12  
**Role:** Critic / Red Team Reviewer  
**Scope:** Full adversarial audit of Phase 0 & Phase 1 deliverables (`docs/research/*`, `docs/adr/0001`–`0012`, `AGENTS.md`, `scripts/*`, `.github/workflows/*`, `game/Packages/manifest.json`, `assets/manifest.yaml`, `docs/STATUS.md`).  
**Verdict:** **Conditional Hold before Gate 1.** The Phase 0/1 research and legal hygiene are unusually thorough, but the repo currently has **real cross-document contradictions**, **broken/unwired CI guardrails**, an **over-scoped M1 disguised as a "weeks" vertical slice**, a **hidden Git LFS quota trap in CI caching**, and **zero live Unity 6.7 LTS verification**. Fix the P0 items before presenting the Gate 1 packet, tighten M1 scope in Gate 1, and gate all unverified tech assumptions behind Phase 3 `spike/*` branches.

---

## 1. Cross-Doc Contradictions & Drift

Every contradiction below was verified directly across the committed Phase 0/1 files:

| # | Contradiction / Drift | Files Involved | Impact |
| --- | --- | --- | --- |
| 1 | **Three-way Blender version drift:** `tooling.md` adopts **Blender `5.3.0`**; `ADR-0011` recommends **Blender `5.2 LTS`** (in Recommendation & Open Questions); `assets/manifest.yaml` header cites **`Blender 5.0`**; `scripts/setup-mac.sh` runs unpinned `brew install --cask blender`. | `docs/research/tooling.md`, `docs/adr/0011-content-generation-3d-and-2d.md`, `assets/manifest.yaml`, `scripts/setup-mac.sh` | Agents and scripts will target conflicting Blender Python APIs (`bpy` changes between 5.0, 5.2 LTS, and 5.3). |
| 2 | **3D/2D AI stack drift:** `tooling.md` lists **TRELLIS** and **TripoSG** as local Mac candidates and adopts **`FLUX.1-schnell`** alone; `ADR-0011` adopts **TRELLIS.2** (explicitly noting upstream is **CUDA-only** and recommending HF ZeroGPU), lists **TripoSR** (not TripoSG), and adopts **`FLUX.2 [klein]` 4B**, **`Z-Image-Turbo`**, and **`Qwen-Image`**. | `docs/research/tooling.md`, `docs/adr/0011-content-generation-3d-and-2d.md` | Contributors following `tooling.md` will try to run CUDA-only 3D models locally or audit the wrong model family (`TripoSG` vs `TripoSR`). |
| 3 | **Stability AI Community License contradiction:** `ADR-0011` **rejects** SF3D, SPAR3D, and SD 3.5 because the Stability AI Community License adds commercial registration and revenue-threshold overhead; `ADR-0012` **approves** Stable Audio Open 1.0 under the exact same license without mentioning registration. | `docs/adr/0011-content-generation-3d-and-2d.md`, `docs/adr/0012-content-generation-voice-and-sfx.md` | Inconsistent legal bar across adjacent content ADRs. Either allow Stability AI Community License (with registration checklist) or ban it uniformly. |
| 4 | **Provenance manifest & tool-path drift:** `ADR-0011` directs contributors to log provenance in `THIRD_PARTY_NOTICES.md` (does not exist), while `AGENTS.md`, `scripts/asset-hygiene`, and `ADR-0012` enforce `assets/manifest.yaml`. `tooling.md` Mac tests (`QT-1`, `QT-2`) reference `tools/blender/make_taco_prop.py` and `tools/blender/make_rigged_dummy.py` (neither exists; repo has `tools/blender/generate_test_taco.py`). `ADR-0012` references `tools/audio/` (repo has `tools/sfx/`). | `docs/adr/0011-content-generation-3d-and-2d.md`, `docs/adr/0012-content-generation-voice-and-sfx.md`, `docs/research/tooling.md`, `scripts/asset-hygiene` | Mac verification checklist fails on copy-paste; agents may write provenance to the wrong file and fail `asset-hygiene`. |
| 5 | **Unpinned UPM package in `manifest.json`:** `game/Packages/manifest.json` references `"com.coplaydev.unity-mcp"` at floating `#main`, contradicting `tooling.md` (`v10.3.0`) and `ADR-0001`/`ADR-0002` exact-pinning rules. | `game/Packages/manifest.json`, `docs/research/tooling.md`, `docs/adr/0001-unity-version-and-ci-strategy.md` | Non-reproducible builds and supply-chain drift on a public repo. |
| 6 | **`Microsoft.Unity.Analyzers` is claimed as enforced but not wired:** `AGENTS.md` and `ADR-0001` claim Unity analyzer warnings are treated as errors in all assemblies, yet `tools/install-unity-analyzers.sh` is never invoked by `ci-unity.yml`, `scripts/setup-mac.sh`, or `scripts/bootstrap-unity-project`, and `game/Assets/Analyzers/` does not exist. In addition, `scripts/compile`'s failure `if` regex checks `error CS[0-9]+:` but omits `error UNT[0-9]+:`. | `AGENTS.md`, `docs/adr/0001-unity-version-and-ci-strategy.md`, `.github/workflows/ci-unity.yml`, `tools/install-unity-analyzers.sh`, `scripts/compile` | False sense of security: `-warnaserror` currently only catches standard C# warnings, not Unity-specific `UNT*` performance/correctness bugs. |
| 7 | **FishNet vs. Plain-C# Simulation Core tension:** `ADR-0006` mandates pure-C# simulation assemblies with **zero `UnityEngine` references**, while `ADR-0002` adopts **FishNet v4**, whose client-side prediction (`Replicate`/`Reconcile`), `Rigidbody` prediction, and `TimeManager` are tightly coupled to Unity `NetworkBehaviour` and Unity Physics. | `docs/adr/0002-netcode.md`, `docs/adr/0006-architecture-and-di.md` | High risk of either duplicating movement physics (one pure-C# sim + one Unity collider/prediction loop that drift) or abandoning pure-C# isolation mid-M1. |
| 8 | **Scope & decision drift across Phase 1 research docs:** `old-project-audit.md` treats 3 weapons vs. more and deferring bots post-MVP as Open Questions, while `game-direction.md` Direction 4 MVP already hard-commits to 6 weapons + bots + 15–20 mutators + FPS/TPS. `feel-references.md` still lists FMOD/Wwise audio middleware as an Open Question even though `ADR-0008` already rejected both on EULA grounds. | `docs/research/game-direction.md`, `docs/research/old-project-audit.md`, `docs/research/feel-references.md`, `docs/adr/0008-audio-stack.md` | Gate 1 packet risks presenting already-decided items as open and unratified scope commitments as settled. |
| 9 | **macOS scripting backend mismatch & day-one CI failure trap:** `ADR-0001` references `mac-mono` Docker/build targets while `scripts/setup-mac.sh` installs `--module mac-il2cpp`. Meanwhile `ci-fast.yml` runs `./scripts/asset-hygiene` without `--allow-uninitialized-metas`, so any push/PR before Mac bootstrap generates `.meta` files will fail CI immediately. | `docs/adr/0001-unity-version-and-ci-strategy.md`, `scripts/setup-mac.sh`, `.github/workflows/ci-fast.yml` | Guaranteed red CI on the very first push if branch rulesets are applied before Mac bootstrap; local Mac builds vs. CI builds may use different scripting backends (Mono vs IL2CPP). |

---

## 2. Scope Creep & Solo + Agent Realism

Direction 4's proposed MVP in `docs/research/game-direction.md` is **not** a "weeks, not months" vertical slice—it is a 4–6 month indie beta wearing an MVP label:

- **FPS + TPS dual perspective:** Supporting both views cleanly is not a camera toggle. It doubles camera math (over-the-shoulder collision + muzzle parallax + anti-corner-peeking rules), requires both a polished first-person viewmodel rig and a readable third-person aiming/recoil rig from day one, and doubles feel-tuning work.
- **6 weapons including a "meme launcher":** Moving from hitscan firearms (pistol, rifle, sniper) to a physical projectile launcher introduces networked projectile spawning, lag-compensated splash damage, self-knockback prediction, and visual projectile interpolation.
- **15–20 mutators:** Mutators interact combinatorially ($C(20, 2) = 190$ pairs; $C(20, 3) = 1,140$ triples). Stacking physics, scale, gravity, ricochet, and explosive deaths breaks capsule colliders, hitboxes, NavMesh pathing, and FishNet client prediction reconciliation.
- **4 hazard-rich micro-arenas + 4 modes (Rumble + FFA DM + 2v2/4v4 Gunfight + KOTH):** Each arena requires blocking, lighting, URP bake, Steam Audio occlusion geometry, NavMesh + off-mesh links for launch pads/pits, and spawn-safety tuning. Gunfight adds team round state; KOTH adds capture zones and objective-aware bot AI.
- **Mutator-aware bots + ragdolls + voice barks + Unity Lobby/Relay + Direct-IP/LAN:** Any two of these are a full milestone on their own when coupled with custom lag compensation.

### Recommended M1 Vertical Slice Tightening (Playtest with Friends in Weeks, Not Months)

| Axis | Current Direction 4 MVP (`game-direction.md`) | Recommended Tight M1 Vertical Slice | Defer to M2 / Post-M1 |
| --- | --- | --- | --- |
| **Perspective** | FPS + TPS | **FPS-only** (remote players render full-body TPS rig; local body shadow-only) | Playable TPS camera toggle + corner-peek policy |
| **Weapons** | 6 (incl. meme launcher) | **3 hitscan weapons** (`projetS2` triangle: Pistol, Auto Rifle, One-Shot Sniper) | Pump Shotgun, SMG, physical projectile Meme Launcher |
| **Arenas** | 4 hazard-rich micro-arenas | **1 Feel Gym + 1 tight micro-arena** (1 hazard type max, e.g., pit or launch pad) | Arenas 2–4 and multi-hazard geometry |
| **Modes** | Rumble + FFA DM + Gunfight + KOTH | **Rumble FFA (5–7 rounds)** + **Classic FFA toggle** (`mutators = off`) | 2v2/4v4 Gunfight, KOTH, Mini-Heist, Co-op Wave |
| **Mutators** | 15–20 free-stacking | **6–8 orthogonal mutators** in exclusive slots (e.g., 1 physics slot, 1 weapon slot, 1 health/scale slot) | 12+ additional mutators & custom deck builder |
| **Bots** | Mutator-aware backfill bots | **M1.0: 2–4 human friends (no bots required)**; **M1.5: simple chase/shoot fill bots** | Mutator-aware / objective-aware Utility AI bots |
| **Audio / Barks** | Steam Audio + full voice barks | **Unity Built-in 3D Audio** (Steam Audio behind flag) + **5–10 placeholder/Kokoro test barks** | Full EN/FR bark bank + Steam Audio geometry occlusion |

---

## 3. Unsupported Assumptions & Stale/Fragile Claims (Required Phase 3 `spike/*` List)

Because the current bootstrap environment is Linux ARM64, **zero Unity code, packages, shaders, or AI models have executed yet**. Every technical decision below is currently paper-only and must be validated via time-boxed `spike/*` branches during Phase 3 before Gate 2:

1. **Unity `6000.7.0f1` `.0f1` Bleeding-Edge Risk (`ADR-0001`, `manifest.json`):** `6000.7.0f1` shipped December 9, 2026 (three days ago). Early `.0f1` releases routinely ship with URP/UI Toolkit regressions and third-party package incompatibilities, and the package version strings in `game/Packages/manifest.json` (`com.unity.inputsystem: 6.7.0`, `com.unity.render-pipelines.universal: 17.7.0`, `com.unity.test-framework: 6.7.0`) have never been resolved by Unity Package Manager.
   - **Spike:** `spike/unity-67-bootstrap` — resolve `manifest.json` on Mac, run `scripts/bootstrap-unity-project`, verify `VContainer v1.19.0` Roslyn Source Generator compiles cleanly under `-warnaserror`, and confirm **GameCI Personal license activation** works on `6000.7.0f1` in GitHub Actions.
2. **FishNet v4.7.4R + `FishyUTP` on Unity `6000.7.0f1` & Custom Lag-Comp (`ADR-0002`, `ADR-0006`):** FishNet v4.7.4R is only documented through Unity `6.6`, `FishyUTP` is a community bridge against `com.unity.services.multiplayer`, and FishNet Free paywalls `ColliderRollback`. A custom server-side capsule/sphere hitbox ring buffer must stay aligned with FishNet's tick clock, client interpolation offset, crouch/scale mutators, and head hitboxes.
   - **Spike:** `spike/netcode-fishnet-lagcomp` — compile FishNet + `FishyUTP` on `6000.7.0f1`, prove the pure-C# simulation boundary (resolving the ADR-0002 vs ADR-0006 tension), and run a 2-client loopback test at 100 ms RTT + 2% packet loss verifying lag-compensated hit accuracy and real KB/s per client.
3. **Unity Relay + Lobby Free Tier Without Payment Method (`ADR-0003`, `ADR-0004`):** Starting a fresh UGS org in December 2026 without entering a credit card and confirming Relay + Lobby + Anonymous Auth work end-to-end with `< 50 ms` EU RTT is unverified.
   - **Spike:** `spike/ugs-relay-lobby` — allocate a live Relay + Lobby join code across two machines in EU without a payment method attached.
4. **Steam Audio `v4.8.1` Native macOS `arm64` Dylib (`ADR-0008`):** `ADR-0008` itself notes that Steam Audio's Unity docs still list macOS as Intel `x64` and do not certify Unity 6.7. Building Valve's C++ SDK for `arm64` in CI is real maintenance overhead if the official `.unitypackage` lacks `arm64`.
   - **Spike:** `spike/steam-audio-mac-arm64` — inspect `v4.8.1` macOS binaries and run a 3D spatialization smoke test in `6000.7.0f1` on Apple Silicon; if broken, ship M1 on Unity Built-in 3D Audio behind `ISpatialAudioBackend`.
5. **Headless Linux NavMesh (`ADR-0009`):** `com.unity.ai.navigation` `2.0.16` is not explicitly certified by Unity for headless Linux Dedicated Server builds.
   - **Spike:** `spike/headless-navmesh` — run `NavMesh.CalculatePath` on a baked arena inside a headless Linux build in CI.
6. **Apple Silicon Unified Memory & AI Content Quality (`ADR-0011`, `ADR-0012`, `tooling.md`):** The primary Mac's chip and unified memory (16 GB vs 24 GB vs 36+ GB) are still unknown. On a 16 GB Mac, running Unity 6.7 Editor + Blender + local `FLUX` / `Kokoro` / `Chatterbox` will thrash swap. Additionally, `Kokoro-82M` has limited emotional shouting range for comedic combat barks, while `Chatterbox` is retired/unmaintained and embeds a Perth watermark.
   - **Spike:** `spike/mac-ai-quality-tests` — run QT-1 through QT-4 on the actual Mac, log peak RAM and inference times, and listen-test Kokoro vs Chatterbox after OGG compression and spatialization.

---

## 4. Hidden Costs, Quota Exhaustion & Performance Risks

### Quota Exhaustion Traps (Permanent €0 Budget)

1. **GitHub Actions 10 GB Cache Eviction -> Silent Git LFS 10 GiB/mo Burn (High Severity):**
   - `ci-unity.yml` caches `game/Library` under **four separate keys** (`test`, `StandaloneWindows64`, `StandaloneLinux64`, `StandaloneOSX`) in the same repo. Four Unity 6 URP `Library/` caches routinely consume **6–12 GB**, exceeding GitHub Actions' **10 GB per-repository cache limit** and triggering LRU eviction of `git-lfs-*`.
   - Once `git-lfs-*` is evicted, every PR runs `git lfs pull` across `unity-tests` and the three build jobs (which currently run on **every PR** to `develop`/`main`), rapidly burning the **10 GiB/month** GitHub Free LFS bandwidth cap.
   - **Public-repo clone trap:** Public forks, bots, and scrapers cloning a public repo can also consume GitHub Free LFS bandwidth. Keep total LFS asset footprint **under 150–200 MiB for M1** (not anywhere near the 1.2 GiB ceiling in `tooling.md`), and restrict full 3-platform builds in `ci-unity.yml` to `push` on `develop` and release tags rather than every PR.
2. **Unity Relay 150 GiB/mo Burn During Bot/Soak Testing (Medium-High Severity):**
   - `ADR-0003`'s `<= 25 KB/s` per client estimate (`~0.72 GiB/hr` for 8 players) assumes tight snapshot compression. Unoptimized FishNet sync of 8 players + 8 bots + ragdolls + projectiles at 60 Hz easily reaches 80–150 KB/s per client (cutting capacity to ~30–50 hours/month). Worse, if an agent accidentally runs an automated soak test with Relay enabled instead of `Tugboat` loopback, it can exhaust the monthly cap in hours.
   - **Mitigation:** Enforce a compile-time/runtime guard (`#if UNITY_CI` or `--offline-loopback` default) so Relay is impossible to initialize in headless/test runs, and log bytes/sec in every playtest.
3. **Hugging Face ZeroGPU 5 min/day Bottleneck (Medium Severity):**
   - Relying on HF Spaces ZeroGPU (`5 min/day` authenticated, subject to public queues) for `TRELLIS.2` means an agent swarm cannot iterate on 3D props in a loop. Treat ZeroGPU strictly as occasional hero-prop concepting; default 90%+ of geometry to deterministic Blender Python scripts + CC0 kits.

### 120–240 Hz Frame-Time & GC-Allocation Risks (4.17 ms Budget at 240 FPS)

1. **Mutator Stacking Physics Chaos:** Combining low-gravity, explosive death knockback, ragdolls, high fire-rate, and ricochet across 8 players + bots can cause Unity `Physics.Simulate` solver spikes (> 4 ms), high-speed capsule tunneling through thin walls, and FishNet reconciliation snap-backs. Enforce exclusive mutator slots, velocity clamps, and capped active ragdolls (e.g., max 4 simultaneous ragdolls, pooled, sleeping after 3 s).
2. **UI Toolkit Layout Dirtiness at 240 Hz:** Driving dynamic crosshair bloom, hitmarkers, damage arcs, or world-space nameplates via layout-affecting USS properties (`left`, `top`, `width`, `height`) triggers per-frame Yoga layout passes. Hot-path HUD elements must use `Painter2D` or `translate`/`scale` transforms, zero-allocation text updates, and a hard `< 0.5 ms` UI budget verified in Unity 6.7's UI Toolkit Profiler.
3. **URP Decal Footprints & Bullet Holes Overdraw:** `feel-references.md` specifies pooled URP Decal Projectors for both bullet holes and footprints. Overlapping decals on integrated GPUs / older friend laptops cause GBuffer/overdraw spikes; cap pools aggressively (e.g., 64 bullet holes, 32 footprints, short fade distance) and expose a graphics-quality toggle.
4. **Voice Bark Audio Memory & Mix Mud:** Pre-baked voice barks across multiple characters × 20+ lines × 2 languages (EN + FR) will waste RAM if imported as `DecompressOnLoad` instead of `CompressedInMemory`. Without strict per-player bark cooldowns (e.g., 4–6 s) and a global simultaneous bark cap (max 2–3), an 8-player Rumble round becomes unintelligible audio spam.

---

## 5. Strategic Challenge to Direction 4 (Steelmanning Direction 3 & Direction 2)

`docs/research/game-direction.md` gives Direction 4 a **4.80 / 5.00** weighted score—a full **0.92 points** ahead of Direction 3 (3.88). That margin is artificially wide because:
- Direction 4 was scored **4.5 / 5** on "Solo + AI €0 Feasibility" despite proposing 6 weapons, 4 arenas, 20 mutators, 4 modes, FPS+TPS, and mutator-aware bots. Scored honestly against that MVP, its feasibility is closer to **3.0 / 5**.
- The rubric weights "Fun at 2, 4, AND 8 players" at 20% while burying "2026 Market Differentiation" at 5%, structurally favoring a party deathmatch over co-op PvE.

### The Strongest Case AGAINST Direction 4 (Hybrid Party Arena)

1. **Mixed-Skill PvP Still Punishes Weaker Friends:** Mutators create funny moments, but they do not erase raw mouse-aim and movement gaps. A strong FPS player with Big Heads, Low Gravity, or Speed Boost often dominates *harder* than in vanilla DM. `game-direction.md`'s own Section 1 shows that in December 2026 even major shooters (*ARC Raiders*, *Marathon*) are adding PvE because pure PvP creates burnout.
2. **The Party-Game Novelty Cliff:** Pure mutator arenas (*ROUNDS*, *Stick Fight*, *Bopl Battle*) shine in 20–40 minute bursts, then stall if there is no shared progression, objective arc, or escalating tension.
3. **Hardest Day-One Netcode Bar:** Competitive PvP puts lag compensation, peekers' advantage, and hit registration under a microscope on match #1. With FishNet Free paywalling `ColliderRollback`, any early desync feels unfair and kills friend-night momentum.

### Steelman for Direction 3 — Co-op PvE Extraction / Objective Heist (*R.E.P.O.* / *Lethal Company* / *DRG* DNA)

- **Aligned with the Real 2026 Indie Breakout Wave:** Nearly every low-budget multiplayer breakout of 2024–2026 (*Lethal Company*, *R.E.P.O.*, *PEAK*, *Lost Bitcoin*) is **co-op PvE**, not PvP.
- **100% Skill-Gap Proof & Solo-Playable:** Works with **1 player** (solo run!), 2 friends, 4 friends, or a chaotic 6–8 player squad—never dead when only 1–2 people are online, and the best shooter player becomes the squad hero instead of the lobby bully.
- **Far More Forgiving Netcode:** Fighting server-authoritative AI enemies tolerates 80 ms Unity Relay latency and avoids the brutal fairness bar of custom PvP lag-compensation rollback on day one.
- **Stronger Viral Pitch:** *"Infiltrate a chaotic Taco Cartel compound with friends, steal the Golden Enchilada, and extract before the Salsa Storm hits"* is a clearer, funnier one-sentence hook than *"arena shooter with mutators."*

### Steelman for Direction 2 — Small-Scale Heist / Cashout Sandbox (*ROB RUN* / *THE FINALS* DNA)

- **Captures the Dec 2026 GTA VI PC Vacuum:** *ROB RUN*'s 549k Steam peak proves PC players are actively craving chaotic crime/heist multiplayer while *GTA VI* remains console-only.
- **Built-in 3-Act Match Stories:** Plan → grab loot → chaotic escape generates better Discord clips than raw kill-count rounds. *(Caveat: heavier level-design and scripting burden than Direction 3 or a tightened Direction 4, making Direction 3 the strongest direct challenger at Gate 1.)*

### Balanced Gate 1 Framing

Do **not** present Direction 4 as a rubber-stamped winner. Present Gate 1 as a clean two-way choice:
- **Choose Direction 4 (Tightened M1)** if the friend group specifically wants fast competitive PvP banter, enjoys 1v1–4v4 duels, and accepts investing early engineering time in custom PvP lag compensation.
- **Choose Direction 3 (Co-op PvE)** if the friend group has wide FPS skill gaps, often plays in 1–4 player groups, or wants a *R.E.P.O.*/*DRG* shared-comedy loop with lower netcode risk.

---

## 6. Prioritized Fix List

### P0 — Must Fix Before Gate 1

1. **Eliminate cross-doc tooling & version contradictions:**
   - Standardize on **one** Blender version (`5.2 LTS` for stability or `5.3.0` for latest) across `docs/research/tooling.md`, `docs/adr/0011-content-generation-3d-and-2d.md`, `assets/manifest.yaml`, and `scripts/setup-mac.sh`.
   - Reconcile `tooling.md` with `ADR-0011` on 3D/2D AI models (`TRELLIS.2` via ZeroGPU vs local, `TripoSR` vs `TripoSG`, `FLUX.2 [klein]` 4B / `Z-Image-Turbo` / `Qwen-Image`).
   - Align the Stability AI Community License policy between `ADR-0011` (rejected) and `ADR-0012` (allowed for Stable Audio Open 1.0).
   - Fix dead paths/filenames: replace `THIRD_PARTY_NOTICES.md` with `assets/manifest.yaml` in `ADR-0011`; align `tools/audio/` vs `tools/sfx/` in `ADR-0012`; fix `QT-1`/`QT-2` script paths in `tooling.md` (`generate_test_taco.py` exists; `make_taco_prop.py` and `make_rigged_dummy.py` do not).
2. **Pin `com.coplaydev.unity-mcp` in `game/Packages/manifest.json`:** Replace `#main` with the exact verified release tag (`#v10.3.0`) to preserve reproducibility and supply-chain safety.
3. **Fix CI/analyzer/bootstrap traps before first push:**
   - Wire `tools/install-unity-analyzers.sh` (or commit the MIT analyzer DLLs + `RoslynAnalyzer` `.meta` once bootstrapped on Mac) so `Microsoft.Unity.Analyzers` actually runs in CI, and add `error UNT[0-9]+:` to `scripts/compile`'s failure regex.
   - Align `scripts/setup-mac.sh` (`mac-il2cpp`) with `ADR-0001` (`mac-mono` / CI target) so local and CI builds match.
   - Ensure `scripts/bootstrap-unity-project` runs on Mac (generating real `.meta` files) **before** enforcing `ci-fast.yml` as a required branch-ruleset check, or CI will fail immediately on `asset-hygiene`.
4. **Fix the CI 10 GB Cache Eviction -> Git LFS Quota Trap:**
   - In `.github/workflows/ci-unity.yml`, stop running all three desktop player builds (`Windows`, `Linux`, `macOS`) on every PR; run `unity-tests` on PRs and full 3-platform builds on `push` to `develop` + release tags.
   - Trim/scope `game/Library` caching so the total Actions cache stays safely below 10 GB and never evicts `git-lfs-*`.

### P1 — Address in Gate 1 Packet / Vision

1. **Tighten M1 scope sharply (if Direction 4 is chosen):** Lock M1 to FPS-only, 3 hitscan weapons (`projetS2` triangle), 1 Feel Gym + 1 micro-arena, 6–8 orthogonal non-conflicting mutators, Rumble FFA + Classic FFA toggle only, and M1.0 human playtest before M1.5 fill bots.
2. **Present a genuine Direction 4 vs. Direction 3 trade-off at Gate 1:** Include the steelmanned Co-op PvE case and corrected feasibility weighting so the direction choice reflects the actual friend group, not a tilted rubric.
3. **Close stale open questions across Phase 1 docs:** Reconcile `old-project-audit.md` weapon/bot questions with the chosen direction, confirm 100% clean-room asset rebuild, and close `feel-references.md`'s stale FMOD/Wwise middleware question per `ADR-0008`.
4. **Capture real hardware baselines:** Record the primary Apple Silicon Mac specs (chip, unified memory, free disk) and reference friend PC specs before locking local AI models and 120–240 Hz performance budgets.

### P2 — Validate via Phase 3 `spike/*` / Design

1. `spike/unity-67-bootstrap`: Validate `6000.7.0f1` package resolution, `VContainer v1.19.0` Source Generator under `-warnaserror`, and GameCI Personal license activation.
2. `spike/netcode-fishnet-lagcomp`: Validate `FishNet v4.7.4R` + `FishyUTP` on `6000.7.0f1`, prove the pure-C# simulation boundary (`ADR-0006` vs `ADR-0002`), test custom server-side hitbox rollback at 100 ms RTT / 2% loss, and measure real KB/s per client.
3. `spike/ugs-relay-lobby`: Verify zero-payment-method UGS Relay + Lobby + Anonymous Auth end-to-end across EU peers (`< 50 ms` RTT) and add hard CI guards against accidental Relay usage.
4. `spike/steam-audio-mac-arm64`: Verify `v4.8.1` native macOS `arm64` dylibs on `6000.7.0f1` (fallback: Unity Built-in 3D Audio for M1).
5. `spike/headless-navmesh`: Verify `com.unity.ai.navigation` `2.0.16` path queries in a headless Linux Dedicated Server build.
6. `spike/mac-ai-quality-tests`: Run QT-1..QT-4 on the actual Mac (unified memory peak, Kokoro vs Chatterbox expressiveness & Perth watermark check, Blender CLI export).
7. `spike/hud-240hz-profile`: Profile UI Toolkit `Painter2D` crosshair, world-space nameplates, and pooled URP decals at high refresh rates to confirm zero per-frame GC allocations and `< 0.5 ms` UI frame time.

---

## Sources

All findings were verified directly from repository files in `paul-ber/nachos-rumble` on 2026-12-12:

- `docs/research/game-direction.md`
- `docs/research/old-project-audit.md`
- `docs/research/feel-references.md`
- `docs/research/tooling.md`
- `docs/adr/0001-unity-version-and-ci-strategy.md` through `docs/adr/0012-content-generation-voice-and-sfx.md`
- `AGENTS.md`, `docs/STATUS.md`, `assets/manifest.yaml`
- `game/Packages/manifest.json`, `game/ProjectSettings/ProjectVersion.txt`
- `.github/workflows/ci-fast.yml`, `.github/workflows/ci-unity.yml`, `.github/workflows/release-draft.yml`
- `scripts/_unity-env.sh`, `scripts/asset-hygiene`, `scripts/bootstrap-unity-project`, `scripts/build`, `scripts/compile`, `scripts/lint`, `scripts/setup-mac.sh`, `scripts/smoke`, `scripts/test`
- `tools/install-unity-analyzers.sh`, `tools/blender/generate_test_taco.py`, `tools/sfx/generate_test_gunshot.py`

## Assumptions

- The permanent €0 budget, public GitHub monorepo (`paul-ber/nachos-rumble`), EU (France) legal validity, and 2–8 friend target audience remain hard constraints through Gate 1.
- GitHub Actions retains its 10 GB per-repository cache limit and GitHub Free retains its 10 GiB/month Git LFS bandwidth cap.
- No Unity Editor execution or Mac hardware audit has occurred yet; all Unity 6.7 LTS and Apple Silicon ML claims remain unverified until executed on macOS.

## Open Questions

1. Will Gate 1 keep **Direction 4 (Tightened M1)** or pivot to **Direction 3 (Co-op PvE)** given the friend group's actual skill spread and typical session size (1–4 vs. 4–8)?
2. Should `6000.7.0f1` remain pinned if `spike/unity-67-bootstrap` hits early `.0f1` breakage in FishNet, VContainer, or GameCI, or should **Unity 6.3 LTS (`6000.3.30f1`)** be kept as a pre-approved fallback?
3. What is the exact unified memory (16 GB / 24 GB / 36+ GB) of the primary Apple Silicon Mac, and what are the lowest-spec friend PCs targeting 120–240 Hz?

## Confidence

**High (92%)** on all cross-document contradictions, missing script/analyzer wiring, unpinned manifest references, and CI cache/LFS quota mechanics (directly inspected in repo files). **High (85%)** on scope-realism and strategic trade-off assessments, subject to the friend group's actual PvP vs. Co-op preference at Gate 1.
