# ADR-0002: Multiplayer Netcode Stack

Status: Proposed
Date: 2026-12-12

## Context

Nachos Rumble 2 is an open-source, cross-desktop (Windows, macOS Apple Silicon, Linux) multiplayer shooter built on Unity 6 LTS for 2–8 friends plus server-side bots, running primarily in a listen-server topology hosted by one player. The repository is public on GitHub and operates under a permanent €0 budget with no payment method on file.

In 2026, the multiplayer ecosystem underwent major vendor consolidation: Hathora shut down its game-hosting platform on May 5, 2026 following its acquisition by Fireworks AI, and Unity ended direct support for Multiplay Game Server Hosting on March 31, 2026 (licensing the software to Rocket Science Group and removing Multiplay Hosting from the Unity 6.3 Editor/runtime). These shutdowns reinforce the need for a netcode stack that keeps simulation and replication independent of any single hosted cloud provider, works cleanly in headless CI builds, and complies with public-repository redistribution rules.

## Decision Criteria

1. **Permanent €0 Cost & Hard Caps**: Free for commercial and non-commercial use with no required payment method, no trials converting to paid plans, and no metered billing.
2. **Shooter Gameplay Quality**: Client-side prediction with server reconciliation and a viable path to lag-compensated hit registration for 2–8 players and server-side bots.
3. **Public-Repo & EU Compliance**: Clean installation via Unity Package Manager (UPM) or NuGet without committing proprietary SDK binaries or violating EULAs; valid for developers and players in the European Union (France).
4. **Cross-Desktop & Unity 6 LTS Support**: Full support for Unity 6 LTS on Windows, macOS (Apple Silicon), and Linux, including Unity 6 Dedicated Server headless builds.
5. **Automated CI Testability**: Built-in or easily scriptable network simulation (latency, jitter, packet loss, out-of-order packets) suitable for deterministic headless tests.
6. **Low Vendor Lock-In**: Pluggable transport layer so relay or NAT traversal providers can be swapped without rewriting gameplay code.

## Options Evaluated

### 1. FishNet v4 (Free, v4.7.4R+) vs. FishNet Pro

- **Exact License**: Verbatim **Apache License 2.0** ([FirstGearGames/FishNet `LICENSE.md`](https://github.com/FirstGearGames/FishNet/blob/main/LICENSE.md), re-verified 2026-12-12 during the independent license audit; older versions carried custom terms that were replaced with standard Apache-2.0 on `main`). Preserve the Apache-2.0 license notice in `THIRD_PARTY_NOTICES.md`.
- **Cost & Free-Tier Hard-Cap Check**: €0 permanently for FishNet Free, no CCU limits, no payment method required. FishNet Pro is a paid tier (not eligible under the €0 budget).
- **EU Validity**: Valid worldwide, including France/EU.
- **Public-Repo Redistribution**: Compliant when referenced via UPM Git URL in `Packages/manifest.json` rather than committing FishNet source directly into the game repository.
- **Feature Paywall Check (Free vs. Pro)**:
  - **Client-Side Prediction & Reconciliation**: **Included in Free** (tick-based prediction including Rigidbody prediction).
  - **Lag Compensation / Collider Rollback**: **Paywalled in Pro** (`ColliderRollback` and `RollbackManager` are Pro-only).
  - **Host Migration**: Not built in (when a listen-server host leaves, the session ends).
- **Platforms, Unity 6 & CI**: Unity 6+ fully supported (v4.7.4R compiles cleanly through Unity 6.6). Default transport (`Tugboat`, built on LiteNetLib) supports Windows, macOS, and Linux. Supports Unity 6 headless Dedicated Server builds with auto-start. `TransportManager` includes a built-in `LatencySimulator` supporting latency, packet loss, and out-of-order packets (including on the host-client). Pluggable transports include `Tugboat` (LAN/Direct-IP/CI), `FishyUnityTransport` (`FishyUTP` for Unity Transport/Relay), and `FishyEOS`.
- **Pros**: Production-proven tick-based prediction in the free tier; clean UPM setup; pluggable transports decouple netcode from relay vendors; strong built-in latency/packet-loss simulator for CI.
- **Cons**: Built-in lag compensation (`ColliderRollback`) is paywalled behind Pro (requires a small custom server-side hitbox history ring buffer); no built-in host migration; keep FishNet Pro strictly excluded and reference Free via pinned UPM tag/SHA rather than vendoring.

### 2. PurrNet (Open-Source Core)

- **Exact License**: MIT License for the core networking library.
- **Cost & Free-Tier Hard-Cap Check**: €0 permanently for the core library (commercial use permitted, no CCU cap). Optional managed relay/support tiers exist separately, while its relay can also be self-hosted or bypassed via other transports.
- **EU Validity**: Valid worldwide, including France/EU.
- **Public-Repo Redistribution**: Fully compliant (MIT) via UPM.
- **Features, Platforms & CI**: Requires Unity 2022+. Core includes client-side rollback prediction **and** documented lag compensation (collider rollback by prediction tick). Host migration is listed as a separate Early Access add-on. Supports pluggable transports (including EOS and standard UDP).
- **Pros**: True MIT license; both prediction and lag compensation available for €0 without a Pro paywall.
- **Cons**: Younger ecosystem and smaller production track record than FishNet or Mirror; host migration is still Early Access; less battle-tested CI/headless tooling documentation for Unity 6.

### 3. Unity Netcode for GameObjects (NGO v2.x) + Unity Transport (UTP)

- **Exact License**: Unity Companion License (UCL) for NGO 2.0.0+ and UTP (NGO 1.x was MIT, but Unity 6.3 deprecates NGO 1.x in favor of 2.x). UCL permits use and distribution only in connection with Unity-dependent projects under a valid Unity Engine license.
- **Cost & Free-Tier Hard-Cap Check**: €0 permanently for NGO + UTP packages; no payment method required for the netcode packages themselves.
- **EU Validity**: Valid worldwide, including France/EU.
- **Public-Repo Redistribution**: Compliant via UPM registry references in `Packages/manifest.json` (do not commit package source).
- **Features, Platforms & CI**: First-party Unity 6 LTS support across Windows, macOS Apple Silicon, Linux, and headless Dedicated Server builds, with native `UnityTransport` network simulation and seamless Unity Relay integration. However, Unity confirmed that **NGO 2.x has neither built-in client-side prediction nor built-in lag compensation** (those features remain in Netcode for Entities).
- **Pros**: First-party Unity 6 maintenance and tightest integration with Unity Relay and Multiplayer Services.
- **Cons**: No built-in prediction or lag compensation, forcing a full custom shooter prediction/reconciliation stack; UCL is less permissive than MIT.

### 4. Mirror Networking

- **Exact License**: MIT License.
- **Cost & Free-Tier Hard-Cap Check**: €0 permanently, no CCU limits, no payment method required.
- **EU Validity**: Valid worldwide, including France/EU.
- **Public-Repo Redistribution**: Fully compliant (MIT) via UPM or source.
- **Features, Platforms & CI**: Unity 6 compatible, cross-desktop, headless Linux/macOS/Windows support, pluggable transports (KCP, Telepathy, UTP/EOS community transports). However, client-side prediction remains experimental ("Researching" in the project README), and lag compensation is Beta and still requires manual physics-world rollback.
- **Pros**: Mature, widely documented, MIT-licensed, easy to learn.
- **Cons**: Prediction and lag compensation are not turnkey for a responsive shooter.

### 5. LiteNetLib-Based Custom Stack

- **Exact License**: MIT License.
- **Cost & Free-Tier Hard-Cap Check**: €0 permanently, no limits.
- **EU Validity**: Valid worldwide, including France/EU.
- **Public-Repo Redistribution**: Fully compliant (MIT) via NuGet/UPM.
- **Features, Platforms & CI**: Reliable UDP library with LAN discovery and a UDP NAT-punching module. Provides no entity replication, snapshot interpolation, RPCs, prediction, or lag compensation.
- **Pros**: Maximum control, zero framework overhead, MIT license.
- **Cons**: High engineering cost to build and maintain replication, spawning, prediction, reconciliation, and scene synchronization from scratch.

### 6. Photon Fusion 2 (v2.1.4 Stable)

- **Exact License**: Proprietary Photon SDK License Terms / EULA. Permits distributing relevant code only as part of a compiled application; restricts standalone redistribution and sublicensing.
- **Cost & Free-Tier Hard-Cap Check**: Free commercial tier is **100 CCU** (hard-capped—excess clients are rejected), limited to **one application per customer**. The 20 CCU plan is non-commercial/development only.
- **EU Validity**: Valid worldwide, including France/EU.
- **Public-Repo Redistribution**: **Non-compliant for public source repositories.** Fusion is distributed as a downloadable proprietary SDK; committing SDK binaries/DLLs to a public GitHub repository violates standalone redistribution restrictions, breaking clean clone-and-build workflows for contributors and CI.
- **Features, Platforms & CI**: Supports Unity 6.0.x and 6.3.x, tick-accurate prediction, lag compensation, Client Host mode with host migration (via snapshots and rebuild callbacks), headless dedicated server builds (self-hosted only), and network condition simulation (debug DLL only; release DLL requires external tools).
- **Pros**: Most complete turnkey shooter netcode feature set (prediction, lag comp, host migration).
- **Cons**: Violates public-repo clean redistribution; tight proprietary vendor lock-in to Photon Cloud (high risk given 2026 multiplayer vendor shutdowns); 1-app commercial free-tier limit.

## Comparison Table

| Option | License | €0 Permanent / Hard Cap | Public-Repo Clean (UPM/NuGet) | Client Prediction | Lag Comp | Host Migration | Unity 6 & Cross-Desktop Headless | CI Net Sim | Vendor Lock-In |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **FishNet v4 (Free)** | Apache-2.0 (`LICENSE.md`) | Yes (no CCU cap) | Yes (UPM Git URL) | Built-in (Free) | Pro-only (custom buffer needed) | No | Yes (Win/macOS/Linux) | Built-in (`LatencySimulator`) | Low (pluggable transports) |
| **PurrNet (Core)** | MIT | Yes (no CCU cap) | Yes (UPM) | Built-in | Built-in | Early Access add-on | Unity 2022+ (Win/macOS/Linux) | Transport-level | Low (pluggable transports) |
| **Unity NGO v2.x + UTP** | Unity Companion License | Yes (packages €0) | Yes (UPM registry) | None | None | No | Yes (first-party) | Built-in (UTP) | Medium (Unity ecosystem) |
| **Mirror** | MIT | Yes (no CCU cap) | Yes (UPM) | Experimental | Beta (manual rollback) | No | Yes | Transport-level | Low |
| **LiteNetLib Custom** | MIT | Yes (no CCU cap) | Yes (NuGet/UPM) | Build from scratch | Build from scratch | Build from scratch | Yes | Custom | None |
| **Photon Fusion 2** | Proprietary EULA | 100 CCU hard cap (1 app) | **No** (proprietary SDK) | Built-in | Built-in | Built-in (callback) | Yes (6.0/6.3) | Debug DLL only | High (Photon Cloud) |

## Recommendation

Adopt **FishNet v4 (Free, v4.7.4R+)** installed via UPM Git URL (never vendored into the repository) as the multiplayer netcode stack for Nachos Rumble 2, paired with:

1. **Pluggable Transports**: Use `Tugboat` (LiteNetLib) for LAN, Direct-IP, and headless CI tests, and `FishyUnityTransport` (`FishyUTP`) for online Relay connectivity (see ADR-0003).
2. **Lightweight Custom Lag Compensation**: Because FishNet's `ColliderRollback` is paywalled in Pro, implement a focused server-side hitbox-history ring buffer (~150–250 LOC) storing capsule/sphere bounds per tick for up to 8 players plus bots. At 8 players and 60 Hz over a 250 ms window (15 ticks), memory and CPU overhead are negligible, and the logic can be unit-tested deterministically in Unity EditMode/PlayMode.
3. **Host-Leave Handling**: Accept that listen-server host disconnection ends the current match for MVP, mitigated by fast re-hosting via lobby join codes (see ADR-0004).
4. **Fallback Option**: Keep **PurrNet (MIT)** as the designated fallback if an early Unity 6.7 LTS vertical-slice spike uncovers friction with FishNet on `6000.7.0f1` or with the custom hit-registration buffer.

**Why not Photon Fusion 2 or NGO 2.x?** Photon Fusion 2's proprietary SDK cannot be redistributed cleanly in a public GitHub repository and introduces single-vendor cloud lock-in. Unity NGO 2.x lacks both client-side prediction and lag compensation out of the box, which would force building a full prediction/reconciliation layer for a shooter.

## Quota Tracking & Safeguards

FishNet v4 Free has **no quotas, no CCU limits, and no external service dependency**. Safeguards focus on license and version hygiene:

- Pin an exact FishNet release tag/commit hash in `Packages/manifest.json` so automated agent builds are reproducible and never pull breaking changes silently.
- Add a CI check verifying that no FishNet source files or proprietary SDK binaries are committed under `Assets/` or `Packages/`.
- Run automated headless PlayMode tests using FishNet's `LatencySimulator` (e.g., 80 ms RTT, 2% packet loss, out-of-order delivery) on every PR touching movement or hit registration.

## Consequences & Risks

- **Custom Lag-Comp Maintenance**: Maintaining a custom server-side hit-history ring buffer adds modest engineering effort compared to a turnkey Pro feature, though keeping it scoped to primitive hitboxes (capsules/spheres) keeps it simple and testable.
- **No Seamless Host Migration**: If the listen-server host crashes or quits, the match ends and another friend must host. For 2–8 friend sessions, this is an acceptable MVP trade-off.
- **License & Pro-Boundary Hygiene**: Reference FishNet Free (`Apache-2.0`) via pinned UPM tag/SHA, retain its Apache-2.0 notice in `THIRD_PARTY_NOTICES.md`, and strictly exclude all FishNet Pro packages or paid extensions.
- **Third-Party Transport Maintenance**: `FishyUTP` is a community-maintained bridge between FishNet and Unity Transport; pinning tested versions and maintaining a thin transport abstraction mitigates breakage across Unity 6 minor updates.

## Sources

- [Hathora Transition Page (GameFabric)](https://gamefabric.com/hathora) — May 5, 2026 Hathora shutdown following Fireworks AI acquisition.
- [Unity Multiplay Hosting Notice](https://docs.unity.com/multiplay-hosting/concepts/pricing-examples) & [Unity 6.3 Upgrade Guide](https://docs.unity.com/en-us/engine/6000.6/manual/upgrade-guides/upgrade-guide-unity63) — March 31, 2026 end of Unity direct Multiplay support and removal from Unity 6.3.
- [FishNet Features](https://fish-networking.gitbook.io/docs/overview/readme/features), [FishNet Pro Features](https://fish-networking.gitbook.io/docs/overview/readme/pro-projects-and-support), [FishNet Unity Compatibility](https://fish-networking.gitbook.io/docs/overview/readme/features/unity-compatibility), [FishNet Releases](https://github.com/FirstGearGames/FishNet/releases), [FishNet LICENSE.md](https://github.com/FirstGearGames/FishNet/blob/main/LICENSE.md), [FishNet Networking Models](https://fish-networking.gitbook.io/docs/guides/high-level-overview/networking-models), [FishNet TransportManager](https://fish-networking.gitbook.io/docs/fishnet-building-blocks/components/managers/transportmanager), [FishNet Tugboat](https://fish-networking.gitbook.io/docs/fishnet-building-blocks/transports/tugboat), [FishyUnityTransport](https://github.com/ooonush/FishyUnityTransport).
- [PurrNet Repository](https://github.com/PurrNet/PurrNet), [PurrNet Lag Compensation](https://purrnet.dev/docs/client-side-prediction/lag-compensation), [PurrNet Packages](https://purrnet.dev/packages), [PurrNet Pricing](https://purrnet.dev/pricing).
- [Unity NGO Repository](https://github.com/Unity-Technologies/com.unity.netcode.gameobjects), [Unity NGO 2.0 License Announcement](https://discussions.unity.com/t/multiplayer-development-status-and-next-milestones-september-2024/1521688), [Unity NGO/Entities Prediction Clarification](https://discussions.unity.com/t/unification-status/1503267), [Unity Companion License](https://unity.com/legal/licenses/unity-companion-license).
- [Mirror Repository](https://github.com/MirrorNetworking/Mirror), [Mirror Client-Side Prediction](https://mirror-networking.gitbook.io/docs/manual/general/client-side-prediction), [Mirror Lag Compensation](https://mirror-networking.gitbook.io/docs/manual/general/lag-compensation).
- [LiteNetLib Repository](https://github.com/RevenantX/LiteNetLib).
- [Photon Pricing and Licensing](https://doc.photonengine.com/photon/current/pricing), [Photon License Terms](https://www.photonengine.com/terms/licenseterms), [Photon Fusion 2 SDK Downloads](https://doc.photonengine.com/fusion/v2/getting-started/sdk-download), [Fusion Network Condition Simulation](https://doc.photonengine.com/fusion/v2/manual/testing-and-tooling/simulating-network-conditions), [Fusion Disconnect/Reconnect & Host Migration](https://doc.photonengine.com/fusion/v2/technical-samples/fusion-disconnect-reconnect).

## Assumptions

- Gameplay targets 2–8 human players plus server-side bots in listen-server matches, where capsule/sphere hitbox rollback is sufficient for fair hit registration.
- Contributors and CI runners have internet access to resolve UPM packages from GitHub and the Unity registry.
- Unity 6 LTS remains the target engine version for the project.

## Open Questions

1. Does `FishyUnityTransport` compile cleanly against the exact Unity 6 LTS + `com.unity.services.multiplayer` version selected during project bootstrap, or does it require a small fork/patch?
2. Should automated CI run two headless Unity Linux processes on loopback (`Tugboat`) or in-process host+client simulation for pull-request latency/packet-loss tests?

## Confidence

**High (85%)** — License terms, feature paywalls (FishNet Free vs. Pro, NGO 2.x prediction gap, Photon EULA), and 2026 shutdowns are directly verified from primary vendor documentation as of December 12, 2026. The main remaining validation is a quick Unity 6 LTS compile/runtime spike of FishNet v4.7.4R + `FishyUTP`.
