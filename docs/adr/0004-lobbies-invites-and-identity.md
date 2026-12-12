# ADR-0004: Lobbies, Invites, and Player Identity

Status: Proposed
Date: 2026-12-12

## Context

Nachos Rumble 2 is distributed via GitHub Releases for Windows, macOS (Apple Silicon), and Linux, without relying on Steam or any store-specific social overlay. Groups of 2–8 friends need a quick way to create a pre-match lobby, configure map/bot settings, invite friends (typically by pasting a short join code into Discord or chat), and play together—plus an offline/LAN path that requires zero internet services or accounts. Under a permanent €0 budget and EU (France) privacy expectations, the identity model should collect no personally identifiable information (PII) and require no account registration.

## Decision Criteria

1. **Permanent €0 Cost & Hard Caps**: No payment method required, no metered billing, and strict rate/quota boundaries.
2. **Zero-Friction Friend Invites**: One short join code pasted into chat should connect a friend into the lobby and match without manual IP/port configuration.
3. **Storefront Independence**: Must work cleanly on standalone GitHub Releases builds across Windows, macOS Apple Silicon, and Linux (no Steamworks dependency).
4. **Privacy & EU/GDPR Simplicity**: Anonymous/local display-name identity with zero PII, email addresses, or external account lock-in.
5. **Public-Repo Compliance**: Clean UPM dependencies without committing proprietary SDK binaries or private server secrets.
6. **Offline & LAN Resilience**: Full support for LAN discovery and Direct-IP joins when playing locally or if cloud lobby services are unavailable.

## Options Evaluated

### 1. Unity Lobby + Unity Authentication (Anonymous Sign-In) + Local Display Name

- **Exact License**: Unity Companion License (UCL) via `com.unity.services.multiplayer` (which supersedes the deprecated standalone Lobby SDK in Unity 6) and `com.unity.services.authentication`, governed by Unity Gaming Services (UGS) Terms of Service.
- **Cost & Free-Tier Hard-Cap Check (verified Dec 2026)**:
  - **Unity Lobby**: On **December 10, 2026**, Unity announced that Lobby, Matchmaking, Leaderboards, and Friends are **free subject to fair use** (reflected on the Unity Gaming Services pricing page).
  - **Unity Authentication**: Unity's Authentication FAQ states the service currently has **no cost**.
  - **Rate Limits**: Published Multiplayer Services SDK limits are **1 request/second per player** for Lobby queries and **1 request/second per player** for session joins (Relay allocations/join codes are separately limited to 60/minute per player).
  - **Hard Cap**: Starting within free limits without payment details blocks UGS access if any paid service limit is exceeded—no surprise charges.
- **EU Validity & Privacy**: Valid in France/EU. Anonymous sign-in creates a device-local player ID with zero credentials or personal data; players choose a local display name stored in local preferences and synced as lobby metadata.
- **Public-Repo Redistribution**: Fully compliant via UPM registry references. Only the public client-side Unity Project ID/environment configuration is referenced; no secret server API keys are committed.
- **Pros**: Native 6-character Lobby join codes; can store the Unity Relay join code inside Lobby data so friends only ever copy/paste **one** code; pre-match ready-up, map/mode/bot settings, and player roster before starting the match; full Windows/macOS/Linux parity.
- **Cons**: Anonymous Unity Authentication tokens cannot be recovered across devices if local storage is wiped (acceptable since there is no cloud account progression in MVP); depends on UGS availability.

### 2. Bare Relay Join Codes (No Lobby Service)

- **Exact License**: Unity Companion License (`com.unity.services.multiplayer` / `com.unity.transport`).
- **Cost & Free-Tier Hard-Cap Check**: Covered under Unity Relay's free tier (50 avg CCU / 150 GiB/month; 60 Relay join codes/minute per player).
- **EU Validity & Public-Repo Redistribution**: Valid in France/EU; clean UPM reference.
- **Pros**: Simplest possible online flow—host allocates a Relay and shares the 6-character Relay code directly; works even if the Lobby service is bypassed.
- **Cons**: No pre-match lobby metadata visible before connecting; host must already have the listen-server running; lacks structured lobby heartbeats and pre-game room state. Best kept as a lightweight fallback mode.

### 3. Epic Online Services (EOS) Lobbies + EOS Connect Device ID

- **Exact License**: Proprietary EOS Developer Agreement for the SDK binaries (PlayEveryWare's Unity plugin wrapper is MIT, but does not cover Epic's SDK).
- **Cost & Free-Tier Hard-Cap Check**: Free for games with no stated fee; SDK release notes specify a limit of **16 concurrent lobbies per player**, subject to Epic's Acceptable Use Policy.
- **EU Validity**: Valid in France/EU; supports Individual developer organizations.
- **Public-Repo Redistribution**: **Friction point.** Native EOS SDK binaries cannot be committed to a public GitHub repository; contributors and CI must obtain them separately from Epic's Developer Portal.
- **Platforms & Identity**: EOS Connect `Device ID` supports anonymous play without an Epic Games account, and works on Windows, macOS (Apple Silicon), and Linux, though Epic's Social Overlay is unavailable on macOS and Linux.
- **Pros**: Free lobbies with generous concurrency; no Epic account required via Device ID.
- **Cons**: Public-repo SDK redistribution friction; no Social Overlay on macOS/Linux; duplicates service vendors if Unity Relay is already used for connectivity.

### 4. LAN Discovery (UDP Broadcast) + Direct-IP Join

- **Exact License**: MIT (`LiteNetLib` / FishNet Discovery addon).
- **Cost & Free-Tier Hard-Cap Check**: €0 permanently, zero quotas, zero external services.
- **EU Validity & Public-Repo Redistribution**: Unrestricted and fully open-source.
- **Pros**: Instant discovery on the same subnet (UDP broadcast / multicast) with zero internet dependency; Direct IP:Port join works across local networks and virtual LANs (ZeroTier/Tailscale); ideal for LAN parties, offline testing, and automated CI.
- **Cons**: Does not traverse residential NAT over the public internet on its own (mDNS and UDP broadcast are link-local only).

### 5. Free Account Systems (Epic Account Services, OAuth, Custom Email/Password Accounts)

- **Exact License**: Varies by provider.
- **Cost & Free-Tier Hard-Cap Check**: Free tiers exist, but account recovery, moderation, and hosting add operational burden.
- **EU Validity & Privacy**: Collecting emails, OAuth profiles, or persistent account identifiers triggers GDPR data-controller obligations (privacy policies, deletion flows, breach handling) in France/EU.
- **Pros**: Cross-device persistent identity and friends lists.
- **Cons**: High friction for 2–8 friends who just want to launch a GitHub Release build and play; unnecessary GDPR surface area for MVP.

## Comparison Table

| Option | Cost & Limits (2026) | Account / PII Needed? | Join Code UX | Pre-Match Metadata | Public-Repo Clean | Cross-Desktop (Win/Mac/Linux) | Works Offline / LAN |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Unity Lobby + Anon Auth** | €0 (free fair-use as of Dec 10, 2026; 1 req/s) | No (anon ID + local name) | Single short code | Yes (map, bots, roster) | Yes (UPM) | Yes | No |
| **Bare Relay Join Code** | €0 (within Relay free tier; 60/min) | No (anon ID + local name) | Single short code | No (must connect first) | Yes (UPM) | Yes | No |
| **EOS Lobbies + Device ID** | €0 (16 lobbies/player; AUP) | No (Device ID) | Lobby ID / code | Yes | **No** (SDK binaries) | Yes (no overlay on Mac/Linux) | No |
| **LAN Discovery + Direct IP** | €0 unlimited | No (local name only) | IP:Port or LAN list | Broadcast packet | Yes (MIT) | Yes | **Yes** |
| **Full Account System (OAuth/EAS)** | €0–paid | **Yes** (PII / GDPR) | Friends list / code | Yes | Varies | Varies | No |

## Recommendation

Adopt a **hybrid, privacy-first lobby and identity architecture**:

1. **Primary Online Lobbies & Invites**: Use **Unity Multiplayer Services Lobby** (`com.unity.services.multiplayer`, free subject to fair use as of December 10, 2026) paired with **Unity Authentication Anonymous Sign-In** ($0). When a host creates an online lobby, the client receives a single short **Lobby Join Code** to paste into Discord/chat. Once players ready up and the host starts the match, the host allocates a Unity Relay session (ADR-0003) and writes the Relay join code into the Lobby data so all connected lobby members transition into the match automatically without entering a second code.
2. **Fallback & Offline Join Paths**:
   - **LAN Discovery**: UDP broadcast discovery on local networks (via FishNet's Discovery addon / LiteNetLib) so friends on the same Wi-Fi/LAN see active games automatically.
   - **Direct IP:Port Join**: Manual `host:port` input for LAN, port-forwarded hosts, or ZeroTier/Tailscale virtual LAN fallback.
   - **Bare Relay Code Fallback**: Allow entering a raw Unity Relay join code if the Lobby service is bypassed or experiencing an outage.
3. **Player Identity**: Strictly **anonymous player ID + user-editable local display name** (sanitized to alphanumeric/basic punctuation, max 20 characters, persisted in local JSON settings). No accounts, passwords, emails, or Steamworks integration.

## Quota Tracking & Safeguards

- **Respect Fair-Use Rate Limits**: Enforce client-side throttling well below Unity's published 1 req/s Lobby query/join limits:
  - Poll Lobby state no faster than every **2–3 seconds** (or use Lobby subscriptions/events where supported).
  - Send host Lobby heartbeats every **15 seconds** (standard Unity guidance to keep lobbies alive without spamming).
  - Debounce "Join" and "Refresh" UI buttons with a 2-second cooldown.
- **Keep CI & Agent Tests Offline**: Never call Unity Authentication or Unity Lobby in automated CI tests; mock `ILobbyService` or use direct `Tugboat` loopback connections.
- **No Secrets in Git**: Keep UGS environment bindings client-safe (no Unity Cloud server-side service account keys or admin tokens in the repository).
- **Data & Output Terms**: Only ephemeral session metadata (lobby name, map ID, bot count, sanitized display names, Relay join code) passes through Unity Lobby; lobbies expire automatically when empty or un-heartbeated.

## Consequences & Risks

- **No Persistent Cross-Device Identity**: Because anonymous Unity Auth tokens are device-bound, reinstalling or switching machines generates a new anonymous Player ID. This is acceptable because MVP has no cloud-hosted progression or bans (see ADR-0005).
- **Fair-Use Policy Ambiguity**: Unity's December 10, 2026 announcement makes Lobby free "subject to fair use" rather than publishing a fixed monthly MAU number. Throttling polling/heartbeats and keeping LAN/Direct-IP + bare Relay codes working protects against abuse flags or future policy shifts.
- **Impersonation in Friend Lobbies**: Local display names are self-chosen and unverified; for private 2–8 friend lobbies joined via shared join codes, this is an acceptable trade-off for zero-friction onboarding.

## Sources

- [Unity Announcement: Matchmaking, Leaderboards, Lobby, and Friends Are Now Free (Dec 10, 2026)](https://discussions.unity.com/t/matchmaking-leaderboards-lobby-and-friends-are-now-free/1743742).
- [Unity Gaming Services Pricing](https://unity.com/products/gaming-services/pricing).
- [Unity Multiplayer Services Rate Limits](https://docs.unity.com/en-us/mps-sdk/rate-limits) — 1 req/s Lobby query and session join; 60/min Relay allocations/codes/joins.
- [Unity Lobby API: Join by Lobby Code](https://docs.unity.com/en-us/oas-lobby/1.0.0) & [Unity MPS Billing & Subservices](https://docs.unity.com/en-us/mps-sdk/mps-billing).
- [Unity Authentication FAQ](https://docs.unity.com/en-us/authentication/faq) & [Unity Anonymous Sign-In](https://docs.unity.com/en-us/authentication/use-anon-sign-in).
- [EOS Lobbies and Sessions](https://dev.epicgames.com/docs/epic-online-services/multiplayer/lobbies-and-sessions/lobbies-and-sessions-introduction?lang=en-US), [EOS SDK Release Notes](https://dev.epicgames.com/docs/epic-online-services/release-notes?lang=en-US&slug=%5B%5B...slug%5D%5D) (16 concurrent lobbies per player), [EOS Crossplay/Platform Notes](https://dev.epicgames.com/docs/epic-online-services/accounts-and-social/crossplay/crossplay-introduction) (Social Overlay unavailable on macOS/Linux).
- [FishNet FAQ (Discovery Addon)](https://fish-networking.gitbook.io/docs/guides/troubleshooting/frequently-asked-questions-faq), [LiteNetLib Repository](https://github.com/RevenantX/LiteNetLib), [IETF RFC 6762 (Multicast DNS)](https://www.rfc-editor.org/info/rfc6762).

## Assumptions

- Friends coordinate game nights out-of-band (e.g., Discord, Matrix, Signal) and only need a short join code rather than an in-game friends list.
- Unity Lobby's December 10, 2026 free fair-use tier remains available without a payment method on file.

## Open Questions

1. Should we expose a public/searchable lobby browser in MVP, or restrict MVP online lobbies to private join-code-only rooms to eliminate moderation/griefing concerns?
2. Should the local display name default to a fun generated placeholder (e.g., `Nacho-4821`) on first launch so players can jump straight into a match without typing?

## Confidence

**High (90%)** — Unity's December 10, 2026 free Lobby announcement, Unity Authentication's $0 anonymous sign-in, and published rate limits are verified directly from primary Unity documentation as of December 12, 2026.
