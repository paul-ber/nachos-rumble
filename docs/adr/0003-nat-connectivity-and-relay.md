# ADR-0003: NAT Connectivity and Relay

Status: Proposed
Date: 2026-12-12

## Context

Nachos Rumble 2 runs as a listen-server shooter for 2–8 friends on Windows, macOS (Apple Silicon), and Linux. Most residential players sit behind symmetric NAT, carrier-grade NAT (CGNAT—common on European/French fiber and mobile ISPs), or strict routers where manual port forwarding is impractical or impossible. Players need a frictionless way to join a friend's hosted match at €0 permanently, without exposing residential IP addresses by default and without violating public-repository SDK licensing rules.

## Decision Criteria

1. **Permanent €0 Budget & Hard Caps**: Usable without entering a payment method, with a hard service block rather than metered overage billing if a free quota is reached.
2. **Residential NAT & CGNAT Traversal**: Works reliably for 2–8 friends across heterogeneous home networks with zero router configuration.
3. **Cross-Desktop Parity**: Full support for Windows, macOS (Apple Silicon), and Linux.
4. **Public-Repo Compliance**: No proprietary native binaries committed to GitHub; clean CI and contributor setup.
5. **EU Validity & Privacy**: Available in France/EU; ideally masks the host's residential IP address from peers.
6. **Resilience**: Primary internet path plus a zero-dependency local/fallback path if a third-party relay is unavailable or capped.

## Options Evaluated

### 1. Unity Relay (via `com.unity.services.multiplayer` + UTP + `FishyUTP`)

- **Exact License**: Unity Companion License (UCL) for Unity Transport (`com.unity.transport`) and Unity Multiplayer Services (`com.unity.services.multiplayer`), governed by Unity Gaming Services (UGS) Terms of Service.
- **Cost & Free-Tier Hard-Cap Check**:
  - **Free Tier (verified Dec 2026)**: First **50 average monthly CCU** free + **3 GiB Relay bandwidth per CCU**, capped at **150 GiB/month** across regions.
  - **Overages (if paid)**: $0.16 per additional average monthly CCU; $0.09/GiB (US/EU) and $0.16/GiB (Asia/Australia).
  - **Payment Method & Hard Cap**: Unity's billing docs state that services with free tiers can be started **without payment information** while within free limits. If a free-tier limit is exceeded without payment details on file, UGS access is **blocked** until payment details are added (and services may be disabled after 30 days)—acting as a **hard cap** with zero risk of accidental charges.
  - **Capacity Math for 2–8 Friends**: An 8-player match averaging ~25 KB/s per player (~200 KB/s total server I/O) consumes ~0.72 GiB/hour, meaning **150 GiB/month supports ~200+ hours/month of full 8-player matches**.
- **EU Validity**: Fully available in France/EU with European relay regions.
- **Public-Repo Redistribution**: Clean UPM package references in `Packages/manifest.json`; no proprietary SDK binaries committed to GitHub.
- **Pros**: Zero router config; works behind CGNAT; masks host residential IP; works on Windows, macOS Apple Silicon, and Linux via `FishyUTP`; integrates natively with Unity Lobby join codes (see ADR-0004).
- **Cons**: 150 GiB/month hard cap; depends on Unity cloud availability; standalone Relay package is deprecated in Unity 6 in favor of `com.unity.services.multiplayer`.

### 2. Epic Online Services (EOS) P2P / NAT Punch-Through + Relay

- **Exact License**: Proprietary Epic Online Services Developer Agreement for the EOS SDK ("Distributable Code" may be distributed in object-code form only as an inseparable part of a compiled game, with a mandatory EULA disclaimer and third-party notices). The community PlayEveryWare Unity plugin wrapper (`com.playeveryware.eos`) is MIT, but that MIT license does **not** cover Epic's SDK binaries.
- **Cost & Free-Tier Hard-Cap Check**: Free for commercial and non-commercial games with no royalty or hosting fees and no credit card indicated for EOS setup (Individual developer organizations are supported). Epic does not publish a fixed numeric CCU/bandwidth quota, though its Acceptable Use Policy states technical limits apply and excess requests may be dropped.
- **EU Validity**: Valid in France/EU; supports Individual developer organizations.
- **Public-Repo Redistribution**: **Friction point.** Native EOS SDK libraries cannot be committed to a public GitHub repository under Epic's Developer Agreement; every contributor and CI pipeline must fetch the EOS SDK separately from the Epic Developer Portal.
- **Auth & Platforms**: Does **not** require players to have Epic accounts—EOS Connect's `Device ID` creates a local anonymous pseudo-account. Supports Windows, macOS (Apple Silicon universal dylib), and Linux. Relay is automatic fallback after P2P punch-through fails, or can be forced relay-only to hide IPs. Note that EOS Social Overlay is unavailable on macOS/Linux, and `FishyEOS` currently has open Linux build issues.
- **Pros**: No published monthly GiB cap; automatic P2P-to-relay fallback; no Epic account required via Device ID.
- **Cons**: Public-repo SDK redistribution friction; open `FishyEOS` Linux issues; heavier setup for open-source contributors.

### 3. Direct IP + UPnP / NAT-PMP (`Tugboat` / LiteNetLib + `Open.Nat`)

- **Exact License**: MIT (`LiteNetLib`, `Open.Nat`).
- **Cost & Free-Tier Hard-Cap Check**: €0 permanently, no quotas, no external services.
- **EU Validity**: Unrestricted.
- **Public-Repo Redistribution**: Fully compliant (MIT).
- **Pros**: Zero vendor dependency, lowest possible latency, works offline/LAN, ideal for automated CI.
- **Cons**: Fails behind CGNAT and routers with UPnP/NAT-PMP disabled; exposes the host's residential IP address; poor UX for non-technical friends.

### 4. Open-Source STUN/TURN & NAT Punch-Through (`LiteNetLib NatPunchModule`, `coturn`)

- **Exact License**: MIT (`LiteNetLib`), BSD-3-Clause (`coturn`).
- **Cost & Free-Tier Hard-Cap Check**: Software is €0, **but** requires a publicly reachable rendezvous/STUN/TURN server. Reliable 24/7 TURN hosting with sufficient bandwidth cannot be obtained permanently for €0 without a credit card (cloud "always free" tiers require card verification).
- **EU Validity**: Unrestricted.
- **Public-Repo Redistribution**: Fully compliant.
- **Pros**: Full control, no vendor lock-in if self-hosted.
- **Cons**: Violates permanent €0 / no-payment-method constraint due to required server infrastructure; NAT punch-through alone fails on symmetric NAT / CGNAT without a TURN fallback.

### 5. Mesh VPN Fallback (Tailscale / ZeroTier)

- **Exact License**: Proprietary managed control plane (open-source client components for Tailscale; BSL/proprietary for ZeroTier).
- **Cost & Free-Tier Hard-Cap Check (verified Dec 2026)**:
  - **Tailscale Personal**: Free for up to **6 users** (unlimited user devices). Note: 6 users is **smaller than an 8-friend lobby** unless using cross-tailnet node sharing.
  - **ZeroTier Personal (effective Aug 4, 2026)**: Free for personal, non-commercial use with **10 devices, 1 network, and 1 network admin** (reduced from historical 25-device limit).
- **EU Validity**: Valid in France/EU.
- **Public-Repo Redistribution**: Not bundled in the game; players install externally.
- **Pros**: Zero code needed inside the game (uses Direct IP / LAN transport); works behind CGNAT; acts as an instant zero-cost escape hatch if cloud relays are down or capped.
- **Cons**: High friend UX friction (every friend must install a VPN client, create an account, and join/approve a network); Tailscale's 6-user cap and ZeroTier's 10-device cap are tight for 8-player groups.

### 6. Photon Cloud Relay

- **Exact License**: Proprietary Photon EULA.
- **Cost & Free-Tier Hard-Cap Check**: 100 CCU commercial free tier (hard-capped, 1 app), tied to Photon SDKs.
- **Public-Repo Redistribution**: Non-compliant (proprietary SDK binaries).
- **Verdict**: Rejected alongside Photon Fusion 2 (see ADR-0002).

## Comparison Table

| Option | Cost / Free Quota (2026) | Card Required? | Hard Cap? | CGNAT Support | Hides Host IP | Public-Repo Clean | Cross-Desktop (Win/Mac/Linux) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Unity Relay (`FishyUTP`)** | €0: 50 avg CCU, 150 GiB/mo | No (within free tier) | Yes (blocks access) | Yes | Yes | Yes (UPM) | Yes |
| **EOS P2P + Relay** | €0: no published GiB cap (AUP limits) | No card indicated | Drops excess (AUP) | Yes (relay fallback) | Optional (relay-only) | **No** (SDK binaries) | Yes (`FishyEOS` Linux issues) |
| **Direct IP + UPnP (`Tugboat`)** | €0 unlimited | No | N/A | **No** | **No** | Yes (MIT) | Yes |
| **Self-Hosted STUN/TURN** | Infrastructure cost (>€0) | Usually yes (VPS/cloud) | Depends on host | Yes (with TURN) | Yes (with TURN) | Yes | Yes |
| **ZeroTier / Tailscale** | €0: ZT 10 devices / TS 6 users | Unconfirmed (legacy no-card) | Yes | Yes | Yes (virtual LAN) | N/A (external app) | Yes |
| **Photon Cloud Relay** | €0: 100 CCU (1 app) | No | Yes | Yes | Yes | **No** (SDK EULA) | Yes |

## Recommendation

Adopt a **dual-transport architecture** behind FishNet's `TransportManager`:

1. **Primary Online Connectivity**: **Unity Relay** via `com.unity.services.multiplayer` + `com.unity.transport` + `FishyUTP`, configured on a UGS project with **no payment method attached** so the 50 avg CCU / 150 GiB/month ceiling acts as an absolute €0 hard cap.
2. **Primary Local / Offline / Fallback Connectivity**: **Direct IP + LAN (`Tugboat` / LiteNetLib)** with optional best-effort UPnP/NAT-PMP (`Open.Nat`) for players who want zero-relay play, plus documented instructions for using **ZeroTier (≤10 devices)** or **Tailscale (≤6 users)** as a player-side fallback if Unity Relay is ever unavailable or exhausted.
3. **Future Escape Hatch**: Keep all relay allocation/join logic behind a thin `IConnectivityProvider` interface so **EOS P2P + Relay** can be added later if community playtesting ever outgrows Unity Relay's 150 GiB/month free tier.

## Quota Tracking & Safeguards

To ensure automated agents, CI pipelines, and playtests never burn through Unity Relay's 50 avg CCU / 150 GiB/month free tier:

- **Never use Unity Relay in CI or automated agent tests**: All automated tests and local editor multi-client runs must default to `Tugboat` on `127.0.0.1`. Gate Relay initialization behind an explicit runtime toggle/environment flag.
- **No Payment Method Policy**: Leave payment information unset on the Unity Gaming Services organization so any accidental spike triggers a hard service block rather than a bill.
- **Bandwidth Budget Discipline**: Enforce a client/server tick rate and snapshot compression budget targeting ≤25 KB/s per client (~0.59 GiB/hour for seven guests plus the host), and log bytes sent/received per match locally so playtesters can monitor consumption.
- **Monthly Dashboard Check**: Check the Unity Cloud Dashboard Relay usage metrics before major playtest weekends; if monthly usage exceeds 75% (112 GiB), switch playtests to Direct IP / ZeroTier fallback until the monthly counter resets.
- **Data & Output Terms**: Relay only forwards opaque gameplay packets and does not store game state or player PII.

## Consequences & Risks

- **Monthly Bandwidth Ceiling**: Heavy public community playtesting could hit the 150 GiB/month hard cap and temporarily block online Relay matches until the next billing cycle. Mitigated by Direct IP / ZeroTier fallback and the `IConnectivityProvider` abstraction for future EOS adoption.
- **UGS Policy Changes**: Unity's 2026 Multiplay exit shows UGS services can change terms or sunset. Keeping gameplay decoupled from UTP via FishNet's `TransportManager` limits migration cost to swapping one transport adapter.
- **Direct IP Privacy**: Players who opt into the Direct IP / UPnP fallback expose their residential IP to peers; the UI should clearly distinguish "Online (Relayed)" from "Direct IP / LAN".

## Sources

- [Unity Gaming Services Pricing](https://unity.com/products/gaming-services/pricing) — Relay free tier: 50 average monthly CCU, 3 GiB/CCU capped at 150 GiB/month.
- [Unity Pricing and Billing Documentation](https://docs.unity.com/en-us/services/pricing-and-billing) — Free-tier start without payment details; access blocked on limit exceedance.
- [Unity Multiplayer Services Billing & Subservices](https://docs.unity.com/en-us/mps-sdk/mps-billing) — Standalone Relay package deprecated in favor of `com.unity.services.multiplayer`.
- [FishyUnityTransport Repository](https://github.com/ooonush/FishyUnityTransport) & [FishNet FishyUTP Docs](https://fish-networking.gitbook.io/docs/fishnet-building-blocks/transports/fishyunitytransport).
- [EOS Overview](https://dev.epicgames.com/docs/epic-online-services/eos-overview?lang=en-US), [EOS Relay Control](https://dev.epicgames.com/docs/en-US/api-ref/enums/eos-e-relay-control), [EOS Device ID](https://dev.epicgames.com/docs/api-ref/functions/eos-connect-create-device-id?lang=en-US), [EOS Developer Agreement](https://onlineservices.epicgames.com/services/terms/agreements), [EOS Acceptable Use Policy](https://onlineservices.epicgames.com/services/terms/aup), [PlayEveryWare EOS UPM](https://github.com/EOS-Contrib/eos_plugin_for_unity_upm), [FishyEOS Issues](https://github.com/ETdoFresh/FishyEOS/issues).
- [LiteNetLib Repository](https://github.com/RevenantX/LiteNetLib), [Open.NAT Repository](https://github.com/lontivero/Open.NAT).
- [Tailscale Pricing](https://tailscale.com/pricing) — Personal free plan: 6 users, unlimited user devices.
- [ZeroTier Pricing](https://www.zerotier.com/pricing/) — Personal free plan effective Aug 4, 2026: 10 devices, 1 network, 1 admin.

## Assumptions

- Typical playtesting involves 2–8 friends playing a few hours per week, staying well under 200 match-hours/month.
- Unity continues to permit starting Unity Relay within its free tier without entering a payment method.

## Open Questions

1. Does Unity Relay's Europe region deliver acceptable RTT (<50 ms) for friends playing across France and neighboring EU countries during our first vertical-slice playtest?
2. Should UPnP (`Open.Nat`) be included in MVP or deferred until players actually request Direct-IP hosting?

## Confidence

**High (85%)** — Unity Relay 2026 pricing/hard-cap behavior, EOS SDK redistribution rules, and 2026 Tailscale/ZeroTier free-tier caps are all verified from primary sources as of December 12, 2026. The main assumption to verify on day one is creating a fresh UGS project without a payment method and confirming Relay allocation works end-to-end.
