# ADR-0005: Backend Services (Stats, Progression, and Matchmaking)

Status: Proposed
Date: 2026-12-12

## Context

Nachos Rumble 2 is a 2–8 friend listen-server shooter with server-side bots, distributed via GitHub Releases under a permanent €0 budget with no payment method on file. Before adding external databases, cloud save APIs, or matchmaking servers, the project needs to decide whether MVP requires any persistent remote backend service for player stats, progression, or matchmaking, or whether local storage plus listen-server session state is the right baseline.

## Decision Criteria

1. **Permanent €0 Cost & Hard Caps**: No server hosting bills, no credit-card-gated "always free" cloud tiers, and no trials or metered tiers that can trigger unexpected charges.
2. **Zero Operational Overhead**: No 24/7 database administration, security patching, backup management, or uptime monitoring for a small open-source project.
3. **Offline & LAN Playability**: Core gameplay, match scoreboards, and player preferences must work with zero backend dependency.
4. **EU/GDPR Simplicity**: Avoid storing personal player data on third-party or self-hosted servers unless strictly necessary.
5. **Future Extensibility**: Cleanly isolate persistence behind an interface so an optional remote backend can be added post-MVP without rewriting gameplay systems.

## Options Evaluated

### 1. None for MVP (Local Save File + Listen-Server Session State)

- **Exact License**: Project-owned code (no third-party backend license).
- **Cost & Free-Tier Hard-Cap Check**: €0 permanently, zero quotas, zero payment methods, zero vendor risk.
- **EU Validity & Privacy**: All data remains strictly on the player's local machine (`Application.persistentDataPath`) or in transient listen-server RAM during a match—zero GDPR server-side data-controller overhead.
- **Public-Repo Redistribution**: Fully self-contained in the repository.
- **Capabilities**:
  - **Match Stats & Scoreboards**: Authoritatively tracked in listen-server memory per match (kills, deaths, assists, objectives, round wins) and replicated to clients for end-of-match summaries.
  - **Player Profile & Lifetime Stats**: Stored locally as versioned JSON (display name, audio/video/control settings, cosmetic preferences, personal lifetime match history).
  - **Matchmaking**: Not needed for 2–8 friends joining via Lobby join codes or LAN discovery (ADR-0004).
- **Pros**: Zero cost, zero latency/outage risk, zero DevOps, 100% offline/LAN compatible, fast MVP delivery.
- **Cons**: Local JSON files are player-editable (not anti-cheat hardened) and do not sync automatically across different computers; no global cross-group leaderboards or public skill-based matchmaking.

### 2. Self-Hostable Open-Source Backend: Nakama (Heroic Labs)

- **Exact License**: **Apache-2.0** for both the Nakama server and client SDKs (commercial use and public-repo client SDK integration fully permitted). Heroic Labs separately sells commercial enterprise/managed hosting.
- **Cost & Free-Tier Hard-Cap Check**: Software license is €0, **but self-hosting is not €0 without infrastructure**. Running Nakama + PostgreSQL/CockroachDB 24/7 requires either a paid VPS or a cloud provider "always free" VM (most of which require a credit card for identity verification and risk billing on egress/storage overages).
- **EU Validity**: Valid in France/EU; self-hosting in an EU region simplifies GDPR data residency, though the operator becomes a data controller.
- **Public-Repo Redistribution**: Fully compliant (Apache-2.0).
- **Pros**: Industry-standard open-source game backend (authoritative RPCs, leaderboards, matchmaking, storage, tournaments); zero vendor lock-in.
- **Cons**: Violates the permanent €0 / no-payment-method constraint due to required 24/7 hosting infrastructure and DevOps maintenance; severe overkill for 2–8 friends.

### 3. Free-Tier Hosted Backends (Unity Cloud Save / Leaderboards, Supabase, PlayFab, Firebase)

- **Unity Cloud Save, Leaderboards & Matchmaker (UGS)**:
  - *License / Terms*: Unity Companion License / UGS Terms of Service.
  - *Cost & Hard-Cap Check (verified Dec 2026)*: Unity made **Leaderboards and Matchmaking free (subject to fair use)** on **December 10, 2026**. **Cloud Save** has a free allowance (plus per-player limits of 2,000 key/value pairs and 5 MiB per access class) and blocks access when free limits are exceeded without payment details.
  - *Verdict*: Viable post-MVP option if simple cloud saves or friend leaderboards are ever wanted at €0, but unnecessary complexity for MVP.
- **Supabase (Free Plan)**:
  - *Cost & Hard-Cap Check*: $0 plan includes 50,000 MAU, 500 MB database, 5 GB egress, and 2 active projects.
  - *Trap*: **Free projects pause automatically after 7 days of inactivity**, which breaks friend groups who play sporadically every few weeks unless manually unpaused.
- **Microsoft PlayFab**:
  - *Cost & Hard-Cap Check*: **Development Mode** is free for evaluation, capped at **1,000 lifetime player-account creations per title** (and 10 dev-mode titles per account); production live-service plans are paid/metered.
  - *Trap*: Not suitable for a permanent €0 public open-source release.
- **Firebase (Spark Plan)**:
  - *Cost & Hard-Cap Check*: Free Spark tier exists for basic Firestore/RTDB, but server-side logic (Cloud Functions) and scaling require upgrading to the Blaze pay-as-you-go plan with a credit card.

## Comparison Table

| Option | License | Permanent €0 (No Card)? | Hard Cap / Overages | Ops Overhead | Offline / LAN | Public-Repo Clean | MVP Fit (2–8 Friends) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **None (Local JSON + Session State)** | Project-owned | **Yes** | N/A (zero quotas) | None | **Yes** | Yes | **Best** |
| **Nakama (Self-Hosted)** | Apache-2.0 | **No** (needs 24/7 VPS/DB) | Host-dependent | High | No | Yes | Overkill for MVP |
| **Unity Cloud Save / Leaderboards** | UCL / UGS ToS | Yes (within free tier) | Yes (blocks access) | Low | No | Yes (UPM) | Good post-MVP option |
| **Supabase Free** | Apache-2.0 / Managed | Yes (pauses after 7d idle) | Yes (free limits) | Low | No | Yes | Poor UX (7-day pause) |
| **Microsoft PlayFab** | Proprietary | **No** (1,000 lifetime dev cap) | Dev-mode only | Low | No | SDK EULA | Rejected (not for live €0) |
| **Firebase (Spark)** | Proprietary | Limited (no Cloud Functions) | Strict Spark caps | Low | No | Yes | Blaze credit-card trap |

## Recommendation

Adopt **no remote backend service for MVP**:

1. **Authoritative Match State**: Track all in-match stats (kills, deaths, score, round wins, bot performance) in listen-server memory and synchronize end-of-match results to all connected clients.
2. **Local Player Profile**: Persist player settings, chosen display name, cosmetic selections, and personal lifetime stats in a versioned JSON file under `Application.persistentDataPath`.
3. **Clean Abstraction for Future Growth**: Define thin `IPlayerProfileStore` and `IMatchStatsSink` interfaces in the core game assembly so that:
   - If simple €0 cloud leaderboards or cloud saves are requested post-MVP, **Unity Leaderboards** (free fair-use as of Dec 10, 2026) or **Unity Cloud Save** can be wired in without touching gameplay code.
   - If a full authoritative progression/matchmaking backend is ever desired and hosting is funded, **self-hosted Nakama (Apache-2.0)** can be added behind the same interfaces.

## Quota Tracking & Safeguards

- **MVP Quotas**: None—local storage and listen-server RAM have zero external quotas or billing surfaces.
- **Local Save Safeguards**:
  - Use atomic write-then-rename when saving local JSON profiles to prevent corruption on crashes.
  - Include a `schemaVersion` field in the save JSON to support forward migrations safely.
  - Cap stored match history (e.g., last 100 matches) so local save files stay small (<1 MB).
- **Post-MVP Gate**: Before enabling any remote backend (e.g., Unity Cloud Save), document its exact free-tier quotas, confirm no payment method is attached, and ensure CI tests remain strictly mocked/offline.

## Consequences & Risks

- **Editable Local Stats**: Players can inspect or edit their local JSON stats file. For a casual 2–8 friend shooter with no competitive ranked ladder, this is harmless and even friendly for debugging/modding.
- **No Automatic Cross-Device Sync**: Moving to a new computer starts with a fresh local profile unless the player copies their JSON file.
- **No Public Skill-Based Matchmaking**: Players match via friend join codes or LAN discovery rather than an automated global queue. If public matchmaking is ever added later, Unity Matchmaker (free fair-use as of Dec 10, 2026) or Nakama can be evaluated in a follow-up ADR.

## Sources

- [Nakama Overview & Licensing](https://heroiclabs.com/nakama/) & [Nakama GitHub Repository](https://github.com/heroiclabs/nakama) — Apache-2.0 server and client libraries; self-hostable (infrastructure separate).
- [Unity Announcement: Matchmaking, Leaderboards, Lobby, and Friends Are Now Free (Dec 10, 2026)](https://discussions.unity.com/t/matchmaking-leaderboards-lobby-and-friends-are-now-free/1743742).
- [Unity Cloud Save Overview](https://docs.unity.com/en-us/cloud-save), [Cloud Save Player-Data Limits](https://docs.unity.com/en-us/cloud-save/concepts/player-data) (2,000 key/value pairs, 5 MiB per access class), [Unity Pricing and Billing](https://docs.unity.com/en-us/services/pricing-and-billing).
- [Supabase Pricing](https://supabase.com/pricing) — Free plan: 50k MAU, 500 MB DB, 5 GB egress, 2 active projects, pauses after 1 week of inactivity.
- [Microsoft PlayFab](https://playfab.com/) — Development Mode free evaluation capped at 1,000 lifetime player-account creations per title.

## Assumptions

- MVP focuses on private 2–8 friend matches (plus bots) rather than public ranked matchmaking or anti-cheat-enforced cosmetic economies.
- Players are comfortable with local-only settings and lifetime stats for MVP.

## Open Questions

1. Should MVP export an optional human-readable match summary (e.g., copy-to-clipboard scoreboard text for Discord) to make friend rivalries fun without needing a cloud leaderboard?
2. Do we want all weapons/cosmetics unlocked by default for MVP so there is zero progression-sync friction when friends play together?

## Confidence

**Very High (95%)** — Avoiding a remote backend for MVP eliminates all cost, quota, uptime, and GDPR risks while matching the 2–8 friend listen-server scope, and all evaluated alternatives (Nakama Apache-2.0, Dec 10, 2026 UGS free-tier updates, Supabase 7-day pause, PlayFab 1,000-account dev cap) are verified from primary sources as of December 12, 2026.
