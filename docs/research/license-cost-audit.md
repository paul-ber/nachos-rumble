# License, Cost & Compliance Audit — Nachos Rumble 2

- **Audit Date:** 2026-12-12
- **Auditor Role:** Independent License & Cost Auditor (Gate 1 Pre-Flight)
- **Scope Audited:**
  - `docs/adr/0001-unity-version-and-ci-strategy.md` through `docs/adr/0012-content-generation-voice-and-sfx.md` (all 12 ADRs)
  - `docs/research/tooling.md`
  - `docs/research/old-project-audit.md`
  - `game/Packages/manifest.json`
  - `.github/workflows/ci-fast.yml`, `ci-unity.yml`, `codeql.yml`, `release-draft.yml`
- **Hard Constraints:** Permanent €0 budget (no payment method, no converting trials, no metered billing), public GitHub monorepo (`paul-ber/nachos-rumble`), solo developer in France (EU), Apple Silicon Mac development.

---

## Executive Summary

Overall compliance hygiene across the 12 ADRs, tooling matrix, workflows, and bootstrap repository is **strong**: zero EU-excluded models slipped into recommendations, zero encumbered third-party binaries or Asset Store packages are committed to git, all GitHub Actions are pinned to 40-character commit SHAs with read-only default `GITHUB_TOKEN` permissions and `lfs: false` in fast-tier CI, and zero personal emails, local user paths, hostnames, or work references appear in the audited files.

However, this independent audit identified **3 Blocking Violations** that must be resolved before Gate 1 sign-off, alongside **11 Warnings / Caveats** to surface in the Gate 1 decision packet:

| Audit Pillar | Verdict | Summary |
| --- | --- | --- |
| **1. €0 Hard Rule** | **Pass (with Warn)** | Zero paid tools, subscriptions, or paid runners adopted. Live UGS Relay no-card verification and `ci-unity.yml` artifact retention (500 MB Free cap) require attention. |
| **2. Free-Tier Safeguards (a/b/c)** | **Fail (Blocking)** | ADR-0001 (GitHub Actions, GitHub LFS, Unity Personal, GitHub Releases) and ADR-0007 / ADR-0011 (Hugging Face ZeroGPU) omit required (a) limits, (b) quota-tracking mechanisms, or (c) output/data terms. |
| **3. License & Commercial Use** | **Fail (Blocking)** | ADR-0012 adopts Stable Audio Open 1.0 as an optional secondary tool without recording its mandatory Stability AI commercial registration and `"Powered by Stability AI"` attribution obligations (which ADR-0011 explicitly rejected for SF3D/SD 3.5). |
| **4. EU Territorial Validity** | **Pass** | Zero EU-excluded models or services adopted (Tencent HY-Motion 1.0 and Hunyuan3D 2.0/2.1 are explicitly hard-rejected). |
| **5. Public-Repo Redistribution** | **Pass** | Zero Asset Store packages, Mixamo files, FMOD/Wwise/EOS/Photon binaries, Sonniss WAVs, or vendored FishNet code committed or referenced. `old-project-audit.md` strictly quarantines `paul-ber/projetS2` as conceptual reference only. |
| **6. Action Pinning & Supply Chain** | **Fail (Blocking)** | All `.github/workflows/*.yml` actions pass (40-char SHAs, read-only default token, no `pull_request_target`, no `lfs: true`). **Fail in `game/Packages/manifest.json`:** `com.coplaydev.unity-mcp` is pinned to a floating `#main` branch instead of an immutable tag or commit SHA. |
| **7. Public Repo Privacy** | **Pass** | Zero personal emails, `/Users/` or `/home/` local paths, hostnames, or work references found across all audited files. |

---

## Blocking Violations (Must Fix Before Gate 1)

### BV-1: Unpinned Floating `#main` Git Reference in `game/Packages/manifest.json`
- **Location:** `game/Packages/manifest.json:3`
- **Finding:** `"com.coplaydev.unity-mcp"` is referenced as `"https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main"`, whereas `docs/research/tooling.md` records the adopted version as `v10.3.0`.
- **Risk:** A floating `#main` branch in a public repository's UPM manifest allows silent upstream code changes, breaking updates, or license changes without a reviewed commit or PR.
- **Required Fix:** Pin `com.coplaydev.unity-mcp` in `game/Packages/manifest.json` to an immutable release tag or 40-character commit SHA (e.g., `#v10.3.0` or its exact commit SHA). Apply the same immutable-pin rule to all future Git UPM entries (FishNet, `FishyUTP`, VContainer, UniTask).

### BV-2: Missing Required Free-Tier Safeguards ((a) Limits, (b) Quota Tracking, (c) Output/Data Terms) & GitHub Actions Artifact Cap Exposure
- **Locations:** `docs/adr/0001-unity-version-and-ci-strategy.md`, `.github/workflows/ci-unity.yml:136,193`, `docs/adr/0007-animation-pipeline.md`, `docs/adr/0011-content-generation-3d-and-2d.md`
- **Findings:**
  1. **GitHub Actions (ADR-0001 & `ci-unity.yml`):** ADR-0001 omits **(a)** GitHub Free's **500 MB pooled Actions artifact + Packages storage allowance** and **10 GiB per-repo Actions cache limit** (standard public-repo runners are free for *compute*, but GitHub billing docs do not grant unlimited artifact storage), **(b)** any concrete quota-tracking mechanism for Actions storage, and **(c)** output/data terms (public logs and artifacts under GitHub ToS). Meanwhile, `ci-unity.yml` uploads Windows, Linux, and macOS builds on every push to `develop` with `retention-days: 14`, which can easily exceed 500 MB across a handful of pushes.
  2. **GitHub LFS (ADR-0001):** Records (a) 10 GiB storage / 10 GiB/mo bandwidth, but **(b)** the concrete quota-tracking mechanism (`scripts/asset-hygiene` 1.5 GiB target / 2.0 GiB hard fail + monthly GitHub Billing check) is only in `docs/research/tooling.md` and missing from ADR-0001 itself; **(c)** public-repo data/output terms are also omitted.
  3. **Unity Personal & GitHub Releases (ADR-0001):** Missing **(b)** periodic revenue-threshold check cadence (Unity Personal) and **(c)** explicit output/data terms (developer IP ownership on Unity Personal; public distribution under GitHub ToS/repo license on GitHub Releases).
  4. **Hugging Face Spaces ZeroGPU (ADR-0007 & ADR-0011):** Records (a) 5 min/day authenticated / 2 min unauthenticated hard cap, but both ADRs omit **(b)** a concrete quota-tracking mechanism (manual-only invocation, never automated in CI or agent loops, checking ZeroGPU's remaining-time status before batches) and **(c)** platform data/output terms (prompts/inputs sent to public Spaces run on third-party Space hardware and may be logged; outputs inherit the underlying MIT/Apache-2.0 model license).
- **Required Fix:**
  - Add explicit (a) limits, (b) quota-tracking mechanisms, and (c) output/data terms to the Free-Tier Safeguards tables in ADR-0001, ADR-0007, and ADR-0011 (cross-referencing `tooling.md` for LFS).
  - Lower `retention-days` on `ci-unity.yml` develop build artifacts from `14` to `1–3` days (or gate full desktop build artifact uploads to `release-draft.yml` / manual `workflow_dispatch`) so `develop` pushes cannot exhaust GitHub Free's 500 MB artifact storage quota.

### BV-3: Stable Audio Open 1.0 Omits Mandatory Stability AI Community License Registration & Attribution Obligations
- **Location:** `docs/adr/0012-content-generation-voice-and-sfx.md:54,96`
- **Finding:** ADR-0012 adopts **Stable Audio Open 1.0** as an optional secondary foley generator under the Stability AI Community License, noting only the `< US$1M` annual revenue threshold and output ownership. Primary verification of the Stability AI Community License confirms two additional mandatory obligations omitted from ADR-0012:
  1. **Mandatory registration with Stability AI** is required for commercial use.
  2. Distributing a product or service using the model requires including the license agreement, a prescribed notice, and prominently displaying **"Powered by Stability AI"** in related product documentation, website, UI, or about page.
  3. The US$1M annual revenue threshold applies **in aggregate across you and your affiliates** regardless of whether the revenue comes from the model, and exceeding it terminates the license.
- **Internal Policy Inconsistency:** ADR-0011 explicitly **rejected** SF3D, SPAR3D, and Stable Diffusion 3.5 for carrying this exact Stability AI Community License registration/revenue overhead.
- **Required Fix:** Before Gate 1, either **(Option A — Recommended)** remove Stable Audio Open 1.0 from ADR-0012's adopted/optional list (matching ADR-0011 and relying on CC0 Kenney/Freesound + Python DSP + jsfxr), or **(Option B)** explicitly document the mandatory Stability AI registration, aggregate affiliate revenue termination cliff, and `"Powered by Stability AI"` attribution requirement in ADR-0012 and enforce it in `assets/manifest.yaml` / `THIRD_PARTY_NOTICES.md`.

---

## Warnings / Caveats to Surface in Gate 1 Packet

1. **FishNet `LICENSE.md` Factual Discrepancy in ADR-0002 (Positive Correction):**
   - ADR-0002 claims FishNet's `LICENSE.md` is a *"custom royalty-free license"* restricting use in competing networking libraries. Direct inspection of `FirstGearGames/FishNet/blob/main/LICENSE.md` on 2026-12-12 shows it is **verbatim Apache License 2.0** (Sections 1–9 + standard appendix, zero custom clauses). Update ADR-0002 to reflect standard Apache-2.0 while retaining the good practice of referencing FishNet Free via UPM Git URL (never vendoring) and keeping paid FishNet Pro excluded.
2. **Unity Companion License (UCL v1.4) Scope on Runtime Packages:**
   - `com.unity.ai.navigation` (`v2.0.16`, ADR-0009), `com.unity.transport`, `com.unity.services.multiplayer`, and `com.unity.services.authentication` (ADR-0003/0004) are governed by **Unity Companion License v1.4** (not MIT). UCL v1.4 allows royalty-free commercial use **only in connection with content authored or distributed under a valid Unity Engine License**; your game remains yours, but Unity owns IP in derivatives of the covered UCL packages themselves. Keep these strictly as unmodified UPM registry dependencies in `manifest.json`.
3. **Unity Gaming Services Relay No-Card Hard Cap Needs Live Day-1 Verification (ADR-0003):**
   - Unity's current pricing/billing documentation confirms Relay's free tier (**50 avg monthly CCU**, **3 GiB/CCU capped at 150 GiB/mo**) and confirms that services offering free tiers can start without payment details and block access on limit exceedance. However, the Unity staff FAQ specifically listing Relay as no-card-required dates from June 14, 2022. Confirm on Day 1 of Phase 1 that a fresh UGS project allocates Relay sessions with **no payment method on file**.
4. **Unity Lobby "Fair Use" Cap & Dashboard Check (ADR-0004):**
   - Unity Lobby became free "subject to fair use" on December 10, 2026 without a fixed numeric MAU/session cap. ADR-0004's client-side rate throttling (2–3s polling, 15s heartbeats) and LAN/Direct-IP/bare Relay fallbacks are well-designed; add a monthly Unity Cloud Dashboard check for Lobby/Auth anomaly notices to close the minor quota-tracking gap.
5. **Tripo Free Legal Documentation Conflict (ADR-0011):**
   - Listed as "Emergency Fallback Only" (`200 credits/mo`), yet ADR-0011 itself flags a conflict between Tripo's pricing/credits documentation and its Terms/Legal Center (CC0 1.0 public outputs). Recommend removing Tripo Free as a fallback or prohibiting any Tripo-generated file from being committed until the terms conflict is resolved.
6. **Non-Commercial `RMBG-1.4` Sub-Dependency in Candidate 3D Models (`TripoSG` / `PartCrafter`):**
   - `TripoSG` (`tooling.md`, Candidate) and `PartCrafter` (ADR-0011, Watchlist) have MIT top-level repos, but their default pipelines pull `RMBG-1.4` (licensed `CC-BY-NC-4.0`, non-commercial). Neither is adopted as primary; if either is ever tested for production assets, replace `RMBG-1.4` with a commercial-safe background remover first.
7. **Unmaintained / Archived Secondary Tools (`Chatterbox`, `Open.NAT`):**
   - **Chatterbox** (MIT, ADR-0012) is retired research / unmaintained as of August 2026, embeds Resemble AI's Perth watermark, and lacks an express output-ownership clause; keep it strictly secondary to **Kokoro-82M** (Apache-2.0).
   - **Open.NAT** (`lontivero/Open.NAT`, MIT, ADR-0003) was archived and made read-only on GitHub on June 8, 2024; defer UPnP or choose a maintained library if Direct-IP UPnP is ever needed.
8. **Copyleft Dev-Tool Boundary (GPLv3 / AGPLv3):**
   - Blender `5.2 LTS`/`5.3.0` (GPL-3.0-or-later), `ahujasid/mcp-for-blender` `v2.4.0+` (GPL-3.0-or-later), FreeMoCap (AGPLv3), Krita (GPLv3), GIMP 3 (GPLv3+), Inkscape (GPL), Audacity (GPLv3), SoX (GPL/LGPL), FFmpeg (LGPL/GPL), and `OHF-Voice/piper1-gpl` (GPL-3.0-or-later) are legally safe **strictly as external authoring tools** whose exported outputs are user-owned. Never vendor their source code, plugins, or binaries into `game/` or release zips.
9. **Commercial Revenue Thresholds to Monitor Post-MVP:**
   - **Unity Personal:** US$200,000 trailing 12-month revenue or funding.
   - **Stable Audio Open 1.0** (only if retained): US$1,000,000 aggregate annual revenue (user + affiliates).
10. **Attribution & Notice Obligations (`CC BY 4.0`, `Apache-2.0`, `CMU Mocap`):**
    - **100STYLE** (CC BY 4.0, ADR-0007), **Steam Audio** (Apache-2.0 `NOTICE`, ADR-0008), **FishNet** (Apache-2.0, ADR-0002), and Apache-2.0 models/tools require retaining license/attribution notices in `THIRD_PARTY_NOTICES.md` and in compiled builds' Credits/About screen where applicable.
    - **CMU Graphics Lab Mocap** (ADR-0007, Secondary/Caution) forbids direct resale of data even in converted form; avoid committing raw/converted CMU `.fbx`/`.bvh` clips to the public repository.
11. **CI Binary Checksum Hardening (`ci-fast.yml`) & Outdated `gitleaks` Note (`tooling.md`):**
    - `.github/workflows/ci-fast.yml:40-44` downloads `gitleaks_8.30.1_linux_x64.tar.gz` via `curl | tar` without verifying its SHA-256 against `gitleaks_8.30.1_checksums.txt`. Add SHA-256 verification for supply-chain hardening. Also note `tooling.md` cites issue #2058 as an open risk, whereas the `v8.30.1` release tarballs and checksums were published on March 21, 2026 (issue closed).

---

## Free-Tier Safeguards Verification Matrix

Every recommended free tier must explicitly record **(a) exact limits**, **(b) concrete quota-tracking mechanism**, and **(c) output/data terms** in its governing ADR.

| Free-Tier Service | Governing ADR | (a) Exact Limits Recorded? | (b) Concrete Quota-Tracking Recorded? | (c) Output / Data Terms Recorded? | Status |
| --- | --- | --- | --- | --- | --- |
| **Unity 6.7 LTS Personal** | ADR-0001 | **Yes** ($200k USD/12mo cap, no card) | **Gap** (no periodic threshold check recorded) | **Gap** (IP ownership / license terms not explicitly stated) | **Fail (BV-2)** |
| **GitHub Actions (Public Repo)** | ADR-0001 | **Partial** (free standard compute noted; **missing** 500 MB artifact storage & 10 GiB cache caps) | **Gap** (no artifact/cache tracking; `ci-unity.yml` uses `retention-days: 14`) | **Gap** (public logs/artifacts ToS not recorded) | **Fail (BV-2)** |
| **GitHub Git LFS (Free)** | ADR-0001 (+ `tooling.md`) | **Yes** (10 GiB storage, 10 GiB/mo bandwidth, fork downloads count, hard cap) | **Partial** (in `tooling.md` via `scripts/asset-hygiene` + monthly Billing check, **missing in ADR-0001**) | **Gap** (public-repo LFS visibility/ToS not in ADR-0001) | **Fail (BV-2)** |
| **GitHub Releases** | ADR-0001 | **Yes** (1,000 assets/release, < 2 GiB/file, unlimited bandwidth) | **Yes** (programmatic `< 2 GiB` check in `release-draft.yml`) | **Gap** (public release distribution/ToS not recorded) | **Warn (BV-2)** |
| **Unity Relay (UGS)** | ADR-0003 | **Yes** (50 avg CCU, 3 GiB/CCU, 150 GiB/mo hard cap; 60/min in ADR-0004) | **Yes** (offline CI, local bytes/match logging, monthly Cloud Dashboard check, 75% / 112 GiB fallback) | **Yes** (opaque gameplay packets only; no stored state or PII) | **Pass** |
| **Unity Lobby & Unity Auth (UGS)** | ADR-0004 | **Yes** (free fair-use Dec 10 2026; 1 req/s query/join; Auth $0) | **Partial** (2–3s polling, 15s heartbeat, 2s debounce, offline CI; add monthly dashboard check) | **Yes** (ephemeral session metadata; auto-expire; anonymous device-local ID, zero PII) | **Warn** |
| **Hugging Face Spaces ZeroGPU** | ADR-0007, ADR-0011 | **Yes** (5 min/day auth, 2 min unauth, 24h reset, hard cap, no card) | **Gap** (no explicit tracking or manual-only / non-CI guard recorded) | **Gap** (Space input/prompt privacy & platform ToS not recorded) | **Fail (BV-2)** |
| **Tripo Free (Emergency Fallback)** | ADR-0011 | **Yes** (200 credits/mo, H2.5 export, no card) | **Yes** (account dashboard check; no payment method) | **Yes** (public CC0 1.0 noted, **with unresolved doc conflict**) | **Warn** |

---

## CI Workflow Security, Action Pinning & Public-Repo Privacy Audit

### GitHub Actions Workflows (`.github/workflows/*.yml`)

| Check | `ci-fast.yml` | `ci-unity.yml` | `codeql.yml` | `release-draft.yml` | Verdict |
| --- | --- | --- | --- | --- | --- |
| **All `uses:` pinned to 40-char commit SHA** | Yes (`checkout`, `setup-dotnet`) | Yes (`checkout`, `cache`, `unity-test-runner`, `unity-builder`, `upload-artifact`) | Yes (`checkout`, `codeql-action/init`, `codeql-action/analyze`) | Yes (`checkout`, `cache`, `unity-builder`, `upload-artifact`, `download-artifact`) | **Pass** |
| **Read-only default `GITHUB_TOKEN`** | Yes (`contents: read`) | Yes (`contents: read`; job-scoped `checks: write` on `unity-tests`) | Yes (`contents: read`; job-scoped `actions: read`, `security-events: write`) | Yes (`contents: read`; job-scoped `contents: write` on `create-draft-release`) | **Pass** |
| **Zero `pull_request_target` triggers** | Yes | Yes | Yes | Yes | **Pass** |
| **Zero `lfs: true` (especially fast-tier CI)** | Yes (`lfs: false`) | Yes (`lfs: false` + cached `.git/lfs/objects`) | Yes (`lfs: false`) | Yes (`lfs: false` + cached `.git/lfs/objects`) | **Pass** |
| **Free standard runners only** | Yes (`ubuntu-latest`) | Yes (`ubuntu-latest`, `macos-15`) | Yes (`ubuntu-latest`) | Yes (`ubuntu-latest`, `macos-15`) | **Pass** |
| **Artifact storage hygiene (500 MB Free cap)** | N/A | **Warn/Fail:** 3 desktop builds × `retention-days: 14` on every `develop` push | N/A | Acceptable (tag-only, `retention-days: 7`) | **Fail (BV-2)** |
| **Downloaded binary checksum verification** | **Warn:** `gitleaks` tarball lacks SHA-256 check | N/A | N/A | N/A | **Warn** |

### Public-Repo Privacy & Redistribution Scan
- **Privacy Scan:** Full regex scan across all 12 ADRs, `docs/research/tooling.md`, `docs/research/old-project-audit.md`, `game/Packages/manifest.json`, and `.github/workflows/*.yml` confirmed **zero** personal email addresses, local filesystem paths (`/Users/...`, `/home/...`), machine hostnames, or employer/work references. Only public GitHub identifiers (`paul-ber/nachos-rumble`, `paul-ber/projetS2`) appear.
- **Repository File Tree Inspection:** Verified via `rg --files` that zero third-party Asset Store packages, Mixamo FBXs, FMOD/Wwise/EOS/Photon binaries, Sonniss WAVs, or vendored FishNet source files exist in the repository.

---

## Full Compliance Ledger

Every adopted, recommended, optional/secondary, or referenced runtime package, dev tool, AI model, dataset, asset source, GitHub Action, and free-tier service across all audited files:

| Item | Category | Source File(s) | Exact License | Cost / Cap | Commercial Use | EU Valid | Public-Repo Safe | Status | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Unity 6.7 LTS (`6000.7.0f1`) Personal** | Engine / Free Tier | ADR-0001, `tooling.md` | Unity Software License (Personal) | €0 (<$200k USD/12mo) | Yes (within cap) | Yes | N/A (external) | **Fail (BV-2)** | Add (b) threshold check & (c) output/data terms to ADR-0001. |
| **Core Unity Packages (`inputsystem` 6.7.0, `urp` 17.7.0, `test-framework` 6.7.0, `ide.rider`, `ide.visualstudio`, `modules.*`)** | Runtime / Editor UPM | `manifest.json`, ADR-0001 | Unity Software / Companion License | €0 | Yes (with Unity) | Yes | Yes (UPM ref) | **Pass** | Clean UPM registry references in `manifest.json`. |
| **CoplayDev MCP for Unity (`v10.3.0`)** | Editor Dev Tool | `manifest.json`, ADR-0001, `tooling.md` | MIT | €0 | Yes | Yes | Yes (UPM Git) | **Fail (BV-1)** | Pinned to `#main` in `manifest.json`; pin to `#v10.3.0` or commit SHA. |
| **GitHub Actions (`ubuntu-latest`, `macos-15`)** | CI Free Tier | ADR-0001, `.github/workflows/*` | GitHub ToS | €0 std compute; 500 MB artifacts / 10 GiB cache | Yes | Yes | N/A | **Fail (BV-2)** | Document 500 MB artifact & 10 GiB cache caps; lower `ci-unity.yml` `retention-days`. |
| **GitHub Git LFS (Free)** | Storage Free Tier | ADR-0001, `tooling.md` | GitHub ToS | €0 (10 GiB / 10 GiB mo) | Yes | Yes | Yes | **Fail (BV-2)** | Copy quota-tracking from `tooling.md` and add data terms to ADR-0001. |
| **GitHub Releases** | Distribution Free Tier | ADR-0001, `release-draft.yml` | GitHub ToS | €0 (<2 GiB/file, 1k assets) | Yes | Yes | Yes | **Warn (BV-2)** | Add explicit (c) public distribution/data terms to ADR-0001. |
| **GitHub Actions (`checkout`, `setup-dotnet`, `cache`, `upload-artifact`, `download-artifact`, `codeql-action`)** | CI Actions | `.github/workflows/*` | MIT | €0 | Yes | Yes | Yes | **Pass** | All pinned to 40-char commit SHAs. |
| **GameCI (`unity-test-runner` v4.4.1, `unity-builder` v6.0.1, `cliVersion` v0.1.79)** | CI Actions / Images | ADR-0001, `ci-unity.yml`, `release-draft.yml`, `tooling.md` | MIT | €0 | Yes | Yes | Yes | **Pass** | Pinned to 40-char commit SHAs; `unityci/editor:ubuntu-6000.7.0f1-*`. |
| **CSharpier (`1.4.2`)** | Dev Tool | ADR-0001, `ci-fast.yml`, `tooling.md` | MIT | €0 | Yes | Yes | Yes | **Pass** | Pinned version in `ci-fast.yml`. |
| **Microsoft.Unity.Analyzers (`1.28.0`)** | Dev Tool / Analyzer | ADR-0001, `tooling.md` | MIT | €0 | Yes | Yes | Yes | **Pass** | Roslyn analyzer, `-warnaserror`. |
| **gitleaks (`8.30.1`)** | Security Dev Tool | ADR-0001, `ci-fast.yml`, `tooling.md` | MIT | €0 | Yes | Yes | Yes | **Warn** | Add SHA-256 verification in `ci-fast.yml`; update closed issue #2058 note in `tooling.md`. |
| **git-lfs (`3.8.1`)** | Dev Tool | `tooling.md` | MIT | €0 | Yes | Yes | Yes | **Pass** | Local/CI CLI. |
| **FishNet v4 Free (`v4.7.4R+`)** | Runtime Netcode | ADR-0002 | **Apache-2.0** (verified on `main`) | €0 (no CCU cap) | Yes | Yes | Yes (UPM Git) | **Warn** | Correct ADR-0002's "custom license" claim to Apache-2.0; never mix in Pro; pin UPM tag/SHA. |
| **Tugboat / LiteNetLib** | Runtime Transport | ADR-0002, ADR-0003, ADR-0004 | MIT | €0 | Yes | Yes | Yes | **Pass** | Used for LAN, Direct-IP, and offline CI tests. |
| **FishyUnityTransport (`FishyUTP`)** | Runtime Transport Bridge | ADR-0002, ADR-0003 | MIT (verified) | €0 | Yes | Yes | Yes (UPM Git) | **Pass** | Pin exact commit SHA/tag when added to `manifest.json`. |
| **Unity Relay (`com.unity.services.multiplayer` + `com.unity.transport`)** | Cloud Free Tier / UPM | ADR-0003 | UCL v1.4 / UGS ToS | €0 (50 avg CCU, 150 GiB/mo hard cap) | Yes (with Unity) | Yes | Yes (UPM ref) | **Warn** | Full (a)/(b)/(c) safeguards present; verify no-card UGS project creation live on Day 1. |
| **Unity Lobby + Unity Auth Anonymous** | Cloud Free Tier / UPM | ADR-0004 | UCL v1.4 / UGS ToS | €0 (fair-use Lobby Dec 10 2026; $0 Auth) | Yes (with Unity) | Yes | Yes (UPM ref) | **Warn** | Add monthly dashboard check for fair-use notices; zero PII. |
| **Open.NAT (`lontivero/Open.NAT`)** | Optional Runtime Lib | ADR-0003 | MIT (verified) | €0 | Yes | Yes | Yes | **Warn** | Archived read-only on GitHub (June 8, 2024); keep optional/deferred. |
| **ZeroTier / Tailscale (Player Fallback)** | External Player App | ADR-0003 | Proprietary / BSL | €0 (ZT 10 dev / TS 6 users) | N/A (external) | Yes | N/A (not bundled) | **Pass** | Documented player-side escape hatch only; never bundled. |
| **Local JSON Save + Listen-Server State** | MVP Backend | ADR-0005 | Project-owned | €0 | Yes | Yes | Yes | **Pass** | Zero remote backend, zero GDPR server-controller overhead. |
| **VContainer (`v1.19.0`)** | Runtime DI | ADR-0006 | MIT | €0 | Yes | Yes | Yes (UPM Git) | **Pass** | Pin exact `v1.19.0` tag when added. |
| **UniTask (`v2.5.11`)** | Runtime Async | ADR-0006 | MIT | €0 | Yes | Yes | Yes (UPM Git) | **Pass** | Pin exact `v2.5.11` tag when added. |
| **Custom Struct Event Bus / Hybrid Utility AI** | Core Game Code | ADR-0006, ADR-0009 | Project-owned | €0 | Yes | Yes | Yes | **Pass** | Pure C#, zero external dependencies. |
| **Unity Playables + `com.unity.animation.rigging` (`6.7.0`)** | Runtime Animation | ADR-0007 | Unity Software / UCL | €0 | Yes (with Unity) | Yes | Yes (UPM ref) | **Pass** | Core Unity 6.7 package. |
| **Quaternius Universal Animation Library** | Animation Assets | ADR-0007 | CC0 1.0 | €0 | Yes | Yes | Yes | **Pass** | Public domain dedication; no attribution required. |
| **Kenney Packs (3D, UI, Audio)** | 3D/2D/Audio Assets | ADR-0007, ADR-0011, ADR-0012, `tooling.md` | CC0 1.0 | €0 | Yes | Yes | Yes | **Pass** | Public domain dedication. |
| **100STYLE Motion Dataset** | Animation Dataset | ADR-0007 | CC BY 4.0 | €0 | Yes | Yes | Yes (with attribution) | **Warn** | Must retain CC BY 4.0 attribution & notice in `THIRD_PARTY_NOTICES.md` and credits. |
| **CMU Graphics Lab Mocap (Secondary)** | Animation Dataset | ADR-0007 | Custom permissive (no data resale) | €0 | Yes (in products) | Yes | **Caution** | **Warn** | Do not commit raw/converted `.fbx`/`.bvh` clips to public repo. |
| **Blender (`5.2 LTS` / `5.3.0`) + Rigify** | Dev Authoring Tool | ADR-0007, ADR-0011, `tooling.md` | GPL-3.0-or-later (outputs user-owned) | €0 | Yes | Yes | Yes (outputs only) | **Pass** | Dev tool only; keep heavy `.blend` masters out of Git LFS. |
| **`ahujasid/mcp-for-blender` (`v2.4.0+`)** | Dev MCP Helper | ADR-0011, `tooling.md` | GPL-3.0-or-later | €0 | Yes | Yes | N/A (local dev tool) | **Pass** | Never vendor GPL addon code into Unity. |
| **FreeMoCap** | Local Mocap Tool | ADR-0007 | AGPLv3 (outputs user-owned) | €0 | Yes | Yes | Yes (exported BVH/FBX) | **Pass** | Local dev tool only; never commit FreeMoCap source into game repo. |
| **Pose2Sim (Backup)** | Local Mocap Tool | ADR-0007 | BSD-3-Clause (except `Whole_body` NC) | €0 | Yes (without `Whole_body`) | Yes | Yes (outputs) | **Warn** | Strictly forbid `Whole_body` model; use Apache-2.0 MediaPipe backend only. |
| **Hugging Face Spaces ZeroGPU (`TRELLIS.2` / `PartLock-CMU`)** | Cloud Free Tier | ADR-0007, ADR-0011 | Platform ToS + MIT / Apache-2.0 | €0 (5 min/day auth hard cap) | Yes | Yes | Yes (outputs) | **Fail (BV-2)** | Add (b) manual-only quota tracking and (c) Space privacy/output terms to ADR-0007 & ADR-0011. |
| **Unity Built-in Audio + Steam Audio (`v4.8.1`)** | Runtime Audio | ADR-0008, `tooling.md` | Unity / Apache-2.0 | €0 | Yes | Yes | Yes (preserve NOTICE) | **Warn** | Preserve Apache-2.0 `NOTICE`; verify Apple Silicon `arm64` dylibs on Mac; desktop-only (`#if !UNITY_WEBGL`). |
| **Unity AI Navigation (`com.unity.ai.navigation` `v2.0.16`)** | Runtime NavMesh | ADR-0009 | **UCL v1.4** (verified) | €0 | Yes (with Unity) | Yes | Yes (UPM ref) | **Pass** | Reference via UPM only; do not modify/extract outside Unity. |
| **Unity UI Toolkit (Unity 6.7 LTS)** | Runtime UI | ADR-0010 | Unity Software License | €0 | Yes (with Unity) | Yes | Yes (plain UXML/USS) | **Pass** | Built-in; zero external licensing risk. |
| **Microsoft TRELLIS / TRELLIS.2** | 3D AI Model | ADR-0011, `tooling.md` | MIT | €0 | Yes | Yes | Yes (outputs) | **Pass** | Run via ZeroGPU (subject to BV-2 fix) or verify MPS port. |
| **TripoSR (Secondary)** | 3D AI Model | ADR-0011 | MIT | €0 | Yes | Yes | Yes (outputs) | **Pass** | Local fallback. |
| **InstantMesh (Secondary)** | 3D AI Model | ADR-0011 | Apache-2.0 (verify sub-models) | €0 | Yes (verify sub-models) | Yes | Yes (outputs) | **Warn** | Verify any sub-model weights before commercial asset use. |
| **TripoSG / PartCrafter (Candidate / Watchlist)** | 3D AI Model | `tooling.md`, ADR-0011 | MIT repo + **RMBG-1.4 (`CC-BY-NC-4.0`)** | €0 | **No with RMBG-1.4** | Yes | **No with RMBG-1.4** | **Warn** | Swap out `RMBG-1.4` for a commercial-safe background remover before any production use. |
| **Tripo Free (Emergency Fallback)** | Hosted 3D Free Tier | ADR-0011 | Public CC0 1.0 (conflicting docs) | €0 (200 credits/mo) | Disputed (doc conflict) | Yes | Public outputs | **Warn** | Resolve doc conflict or drop from ADR-0011 before using. |
| **Instant Meshes** | 3D Retopo Tool | ADR-0011 | BSD-3-Clause-style | €0 | Yes | Yes | Yes (outputs) | **Pass** | Local tool. |
| **MPFB2 (MakeHuman Core)** | Character Rig Tool | ADR-0011 | GPLv3 (code) + CC0 (core assets) | €0 | Yes | Yes | Yes (exported meshes) | **Pass** | Local Blender addon; core base meshes are CC0. |
| **Material Maker (`v1.8`)** | Procedural PBR Tool | ADR-0011 | MIT | €0 | Yes | Yes | Yes (`.ptex` & PNGs) | **Pass** | Local tool; text-diffable `.ptex` graphs. |
| **Krita / GIMP 3 / Inkscape** | 2D Art Tools | ADR-0011, `tooling.md` | GPLv3 / GPLv3+ / GPL (outputs user-owned) | €0 | Yes | Yes | Yes (exported PNG/SVG) | **Pass** | Dev tools only; keep heavy `.kra`/`.xcf` masters out of LFS. |
| **Poly Haven / ambientCG** | PBR Texture Libraries | ADR-0011 | CC0 1.0 | €0 | Yes | Yes | Yes | **Pass** | Public domain dedication. |
| **`mflux` + FLUX.2 `[klein]` 4B / FLUX.1 `[schnell]` / Z-Image-Turbo / Qwen-Image** | Local 2D AI Models | ADR-0011, `tooling.md` | MIT (`mflux`) + Apache-2.0 (weights) | €0 | Yes | Yes | Yes (outputs) | **Pass** | 100% local Apple Silicon; FLUX.2 `[dev]` & `[klein]` 9B remain banned. |
| **Kokoro-82M (`mlx-audio` / `kokoro-onnx`)** | Local timing reference | ADR-0012, `tooling.md` | Apache-2.0 (weights) / MIT (wrappers) | €0 | Yes | Yes | Yes (outputs) | **Pass** | Local Apple Silicon MLX/ONNX; English & French. |
| **Chatterbox (Resemble AI, Secondary)** | Secondary Local TTS | ADR-0012, `tooling.md` | MIT (retired Aug 2026; Perth watermark) | €0 | Yes (caveats) | Yes | Yes | **Warn** | Unmaintained; no express output-ownership clause; Perth watermark. |
| **Orpheus TTS / Nari Labs Dia / CosyVoice (Backup)** | Backup Local TTS | ADR-0012, `tooling.md` | Apache-2.0 | €0 | Yes | Yes | Yes (outputs) | **Pass** | Local Apple Silicon backup models. |
| **Piper (`rhasspy/piper` / `OHF-Voice/piper1-gpl`)** | Fallback Local TTS | ADR-0012, `tooling.md` | MIT / GPL-3.0-or-later; **per-voice licenses** | €0 | Voice-dependent | Yes | Voice-dependent | **Warn** | Audit each individual voice card before committing any output. |
| **Freesound (strictly `CC0 1.0` filtered)** | SFX Library | ADR-0012, `tooling.md` | CC0 1.0 (filtered) | €0 | Yes | Yes | Yes | **Pass** | Strictly ban `CC-BY-NC`; log provenance in `assets/manifest.yaml`. |
| **jsfxr / jfxr / Python DSP (`numpy`/`scipy`)** | Procedural SFX | ADR-0012, `tooling.md` | Apache-2.0 / Unlicense / BSD-3-Clause | €0 | Yes | Yes | Yes | **Pass** | Deterministic, zero-LFS scripts. |
| **Audacity / SoX / FFmpeg** | Audio Post-Processing | ADR-0012, `tooling.md` | GPLv3 / GPL+LGPL / LGPL+GPL (outputs user-owned) | €0 | Yes | Yes | Yes (outputs only) | **Pass** | Dev CLI/GUI tools only; never vendor binaries. |
| **Stable Audio Open 1.0 (Optional Secondary)** | Local SFX AI Model | ADR-0012, `tooling.md` | **Stability AI Community License** | €0 (<$1M rev + reg) | Conditional (reg + attribution) | Yes | Conditional (notice + attribution) | **Fail (BV-3)** | Missing mandatory commercial registration & `"Powered by Stability AI"` notice in ADR-0012; recommend removing to match ADR-0011. |
| **Explicitly Rejected Items** (`Hunyuan3D`, `HY-Motion 1.0`, `Mixamo`, `FMOD`, `Wwise`, `Photon Fusion 2`, `EOS` binaries, `Sonniss GDC v2.0`, `ElevenLabs Free`, `F5-TTS`, `AudioGen`, `TangoFlux`, `AMASS`/`SMPL`/`MDM`/`MoMask`, `LAFAN1`, `Bandai Namco`, `FLUX.2 [dev]`/`[klein]` 9B, `SF3D`/`SPAR3D`/`SD 3.5`, `PlayFab`, `Supabase`, `projetS2` encumbered assets) | Rejected / Quarantined | ADRs 0002–0012, `tooling.md`, `old-project-audit.md` | Various (EU-excluded, NC, proprietary EULA, no public-repo) | — | — | — | — | **Pass (Properly Excluded)** | All correctly disqualified and absent from repo & `manifest.json`. |

---

## Sources

- [FirstGearGames/FishNet `LICENSE.md` (Apache License 2.0)](https://github.com/FirstGearGames/FishNet/blob/main/LICENSE.md)
- [Fish-Networking Legal Restrictions Documentation](https://fish-networking.gitbook.io/docs/overview/readme/legal-restrictions)
- [Stability AI — `stable-audio-open-1.0` Model Card & Community License](https://huggingface.co/stabilityai/stable-audio-open-1.0)
- [Unity Companion License v1.4](https://unity.com/legal/licenses/unity-companion-license)
- [Unity Gaming Services Pricing](https://unity.com/products/gaming-services/pricing)
- [Unity Gaming Services Pricing and Billing Documentation](https://docs.unity.com/en-us/services/pricing-and-billing)
- [GitHub Actions Billing Documentation (Public Repos & 500 MB Storage Allowance)](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- [GitHub Changelog — `macos-15` Standard Hosted Runner GA](https://blog.github.com/changelog/2025-04-10-github-actions-macos-15-and-windows-2025-images-are-now-generally-available/)
- [Hugging Face Spaces ZeroGPU Documentation](https://huggingface.co/docs/hub/main/spaces-zerogpu)
- [CoplayDev/unity-mcp `LICENSE` (MIT)](https://github.com/CoplayDev/unity-mcp/blob/beta/LICENSE)
- [gitleaks Issue #2058 (`v8.30.1` release artifacts published March 21, 2026)](https://github.com/gitleaks/gitleaks/issues/2058)
- [ooonush/FishyUnityTransport Repository (MIT)](https://github.com/ooonush/FishyUnityTransport)
- [lontivero/Open.NAT Repository (MIT, archived June 8, 2024)](https://github.com/lontivero/Open.NAT)

## Assumptions

- Paul remains a solo indie developer in France (EU) operating on GitHub Free with **no payment method attached** to GitHub, Unity Gaming Services, or Hugging Face.
- Annual Unity-related revenue/funding remains below US$200,000 USD (Unity Personal cap).
- All GPLv3/AGPLv3 tools (Blender, FreeMoCap, Krita, GIMP, Inkscape, Audacity, SoX, FFmpeg, `mcp-for-blender`) are used strictly offline during development and never linked into or distributed with the game builds.
- Future Phase 1 UPM packages (FishNet, `FishyUTP`, VContainer, UniTask, UGS Multiplayer/Auth, AI Navigation, Steam Audio) will be pinned to immutable versions/tags/SHAs when added to `game/Packages/manifest.json`.

## Open Questions

1. **Stable Audio Open 1.0 (BV-3):** Should we remove Stable Audio Open 1.0 from ADR-0012 (recommended, matching ADR-0011's rejection of Stability AI Community License) or keep it with mandatory registration and `"Powered by Stability AI"` notices?
2. **Develop Build Artifacts in `ci-unity.yml` (BV-2):** Should `ci-unity.yml` drop `retention-days` from `14` to `1–3` days on `develop` pushes, or skip uploading full desktop build zips on `develop` pushes altogether (relying on `release-draft.yml` for packaged zips) to stay safely under GitHub Free's 500 MB artifact storage allowance?
3. **UGS Relay Live No-Card Test:** Does creating a fresh Unity Gaming Services project in December 2026 still allow allocating Relay sessions without adding a payment method? (To be confirmed on Day 1 of Phase 1.)
4. **Tripo Free Fallback:** Should Tripo Free be removed from ADR-0011 entirely given its unresolved license documentation conflict?

## Confidence

**High (92%)** — All 12 ADRs, `tooling.md`, `old-project-audit.md`, `manifest.json`, and all 4 GitHub workflows were audited directly, and key license/billing claims (FishNet `LICENSE.md`, Stability AI Community License, Unity Companion License v1.4, UGS Relay pricing/billing, GitHub Actions public-repo runner/artifact billing, Hugging Face ZeroGPU, `CoplayDev/unity-mcp`, `FishyUnityTransport`, `Open.NAT`, `gitleaks 8.30.1`) were independently verified against primary online sources on 2026-12-12. Minor uncertainty remains only on live UGS no-card Relay provisioning until executed on a fresh project.
