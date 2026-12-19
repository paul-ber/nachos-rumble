# ADR-0001: Unity 6 LTS Pin, Analyzer Enforcement, and Zero-Cost CI/LFS Strategy

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

Nachos Rumble 2 is built on Unity 6 (LTS, URP, C#) with a permanent €0 budget, a public GitHub monorepo (`paul-ber/nachos-rumble`), and desktop targets (Windows, macOS, Linux/Steam Deck). We must pin an exact Unity 6 LTS patch version supported by both local macOS Apple Silicon development and free GitHub-hosted CI runners via GameCI, enforce `Microsoft.Unity.Analyzers` warnings as errors in our assemblies, and protect GitHub Free's Git LFS monthly bandwidth quota.

## Decision Criteria

1. **LTS longevity:** Active standard LTS support window as of December 2026.
2. **GameCI availability:** Prebuilt `unityci/editor` Docker images for `base`, `windows-mono`, `linux-il2cpp`, and `mac-mono`, plus GameCI macOS host runner support.
3. **Cost (€0 permanently):** Free Unity Personal license, GitHub-hosted standard runners (free for public repos), zero paid runners or LFS data packs.
4. **Public-repo safety:** Pin all GitHub Actions to full commit SHAs, read-only default `GITHUB_TOKEN`, no `pull_request_target`, external contributor workflow approval, secret scanning + push protection.
5. **Code-first & agent friendliness:** Deterministic headless CLI compilation, testing, and builds; zero hand-written `.meta` GUIDs.

## Options Evaluated

### Unity LTS Version

| Option | Support Status (Dec 2026) | GameCI `unityci/editor` Tags Verified | Pros | Cons |
| --- | --- | --- | --- | --- |
| **Unity 6.7 LTS (`6000.7.0f1`)** (Released 2026-12-09) | 2 years regular LTS (through Dec 2028) | Yes: `ubuntu-6000.7.0f1-{base,windows-mono,linux-il2cpp,mac-mono,webgl}-4.0.0` verified on Docker Hub | Longest support window; core-locked Input System & Test Framework (`6.7.0`); URP `17.7.0` with Upscaler Priority list (STP, FSR 1–4, DLSS 4.x, MetalFX); mature UI Toolkit 6.7 features | Brand-new `.0f1` patch — expect minor early patch bumps (`6000.7.1f1+`) |
| **Unity 6.3 LTS (`6000.3.30f1`)** | 1 year remaining (through Dec 2027) | Yes: `6000.3.30f1` tags verified on Docker Hub | Battle-tested patch line | Shorter support horizon; misses Unity 6.7 URP/UI Toolkit improvements |
| **Unity 6.0 LTS (`6000.0.x`)** | Standard LTS ended Oct 2026 | Yes | Older tutorials | Out of standard LTS support |

### CI Secret Scanning & Formatting

- **Gitleaks OSS binary (`v8.30.1`, MIT)** downloaded directly in CI vs `gitleaks/gitleaks-action`: running the MIT binary directly has zero risk of organization/action license-key gates while remaining 100% free and fast.
- **CSharpier (`v1.4.2`, MIT)** via `.NET 10 SDK`: deterministic, opinionated C# formatter with zero configuration bikeshedding.
- **Microsoft.Unity.Analyzers (`v1.28.0`, MIT)** + per-assembly `csc.rsp` (`-warnaserror`) + `.editorconfig` severity escalation: catches Unity-specific correctness and performance bugs at compile time.

## Recommendation

1. **Pin Unity 6.7 LTS (`6000.7.0f1`)** in `game/ProjectSettings/ProjectVersion.txt`, updating smoothly to `6000.7.xf1` maintenance patches as they ship.
2. **Run two-tier CI on GitHub-hosted standard runners (free for public repos):**
   - **Fast Tier (`.github/workflows/ci-fast.yml`):** Every push and PR on `ubuntu-latest`, `lfs: false` (zero LFS bandwidth consumed), running CSharpier, gitleaks, commit-identity check, `scripts/asset-hygiene`, and `scripts/check-generated-files`.
   - **Unity Tier (`.github/workflows/ci-unity.yml`):** PRs and pushes to `develop`, via SHA-pinned `game-ci/unity-test-runner@v4.4.1` and `game-ci/unity-builder@v6.0.1` (`cliVersion: v0.1.79`), restoring `.git/lfs/objects` from `actions/cache` (keyed on sorted `git lfs ls-files -l` SHA-256) and caching `game/Library`. Run EditMode and PlayMode on PRs to `main` and `develop` and on pushes to `develop`. Only successful `develop` pushes run the desktop build jobs (Windows and Linux on `ubuntu-latest`, macOS on `macos-15`). This cuts per-PR build time and cache traffic. A platform-specific packaging failure may surface after merge. Revisit if such failures recur.
   - **Draft Releases (`.github/workflows/release-draft.yml`):** Tag `vX.Y.Z` on `main` builds all three desktop targets, enforces `< 2 GiB` per zip (GitHub Releases asset cap), generates `SHA256SUMS.txt` + release notes + unsigned-build opening instructions, and creates a **draft** release for Paul to publish manually.
   - **Bonus security (`.github/workflows/codeql.yml`):** CodeQL C# in `build-mode: none`, plus Dependabot for Actions, secret scanning with push protection, and branch rulesets on `main` and `develop`.
3. **Strict Linux ARM64 Host Policy:** Unity Editor and its Licensing Client do not support Linux ARM64. All local Unity compilation, `.meta` generation (`scripts/bootstrap-unity-project`), and CoplayDev MCP Editor sessions run on Paul's Apple Silicon Mac (or x86_64 Linux / GameCI).

## Free-Tier Limits, Licenses & Quota Safeguards

| Service / Tool | License | Commercial Use | EU Valid | Public-Repo Redistributable | (a) Exact Free-Tier Limits | (b) Quota Tracking & Safeguards | (c) Output & Data Terms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Unity 6.7 LTS Personal | Unity Software License (Personal) | Yes (< $200k USD/12mo) | Yes | N/A (external engine) | Free up to **$200k USD** trailing 12-month revenue/funding; no credit card required; hard eligibility threshold. | Reviewed annually and before any commercial launch; license secrets stored only in GitHub Actions secrets (`UNITY_EMAIL`, `UNITY_PASSWORD`, `UNITY_LICENSE`). | Author owns 100% of compiled game builds and project source; disable optional Editor telemetry where configurable. |
| GitHub Actions (Public Repo) | GitHub ToS | Yes | Yes | N/A | Unlimited minutes on standard hosted Linux/macOS/Windows runners for public repos; **500 MB pooled** Actions artifact + Packages storage (account-wide); **10 GiB** Actions cache cap per repo (LRU eviction). | `ci-unity.yml` caps `develop` build & test artifact retention at **3 days** (`retention-days: 3`), shares a single `unity-library-ubuntu-*` cache key to reduce eviction pressure on `git-lfs-*`, and audits `Settings -> Billing -> Actions` monthly. Zero larger/paid or self-hosted runners. | Author owns all build artifacts; workflow logs & artifacts are publicly visible on public repos (never print secrets). |
| GitHub Git LFS (Free) | GitHub ToS | Yes | Yes | N/A | **10 GiB storage + 10 GiB/month bandwidth** account-wide (public + private; fork downloads count against owner). Hard cap disables LFS until next month without a payment method. | `lfs: false` in fast-tier CI; `actions/cache` restores `.git/lfs/objects` in Unity-tier CI; repo LFS working budget **≤ 1.5 GiB** (hard alarm 2.0 GiB); heavy raw masters gitignored in `assets-src/heavy-masters/`; checked twice monthly in GitHub Billing UI. | Author retains copyright over committed assets; public repo means committed LFS objects are publicly downloadable. |
| GitHub Releases | GitHub ToS | Yes | Yes | N/A | Up to **1,000 assets** per release, **< 2 GiB per file**, unlimited total size & download bandwidth. | `release-draft.yml` programmatically enforces `< 2147483648` bytes per zip and creates **draft** releases only; Paul reviews and publishes manually. | Author owns release binaries; published releases are publicly downloadable worldwide. |
| GameCI Actions & Images | MIT | Yes | Yes | Yes (referenced by SHA) | Free forever; pinned by 40-char commit SHA and `cliVersion`. | Pinned in `.github/workflows/` + weekly Dependabot PRs. | MIT; no claim on build outputs. |
| CoplayDev MCP for Unity `v10.3.0` | MIT | Yes | Yes | Yes (pinned UPM tag `#v10.3.0`) | Free forever; Editor-only dev tool. | Pinned to `#v10.3.0` in `game/Packages/manifest.json`. | MIT; never shipped in player builds. |
| CSharpier `1.4.2` | MIT | Yes | Yes | N/A (dev tool) | Unlimited local & CI use. | Version-pinned in `ci-fast.yml` & `setup-mac.sh`. | MIT; outputs owned by author. |
| gitleaks `8.30.1` | MIT | Yes | Yes | N/A (dev tool) | Unlimited standalone OSS CLI (no Action license key). | Version + SHA-256 verified in `ci-fast.yml`. | MIT; local/CI scan only. |
| Microsoft.Unity.Analyzers `1.28.0` | MIT | Yes | Yes | Yes (scripted NuGet fetch) | Unlimited Roslyn compile-time analyzer. | Installed by `tools/install-unity-analyzers.sh` in `setup-mac.sh` & `ci-unity.yml`; auto-labeled `RoslynAnalyzer` by `AssetImportEnforcer`. | MIT; compile-time only, not shipped in builds. |

## Consequences & Risks

- **Early `.0f1` risk:** Unity `6000.7.0f1` shipped 2026-12-09. If GameCI Personal-license activation or a package hits an early `.0f1` bug (a 2026 GameCI issue was observed on `6000.3` Personal activation timestamps), fallback is upgrading to `6000.7.1f1+` or pinning `6000.3.30f1` LTS.
- **Initial `.meta` generation:** Because this bootstrap host is Linux ARM64, authentic `.meta` files and `Bootstrap.unity` are generated on the first run of `./scripts/bootstrap-unity-project` on Paul's Mac rather than hand-fabricated.
- **WebGL impact:** Unity 6.7 LTS + URP fully supports WebGL (`ubuntu-6000.7.0f1-webgl-4` image exists); nothing in this ADR blocks a future web target.

## Local Mac installation

Use the [Unity CLI](https://docs.unity.com/en-us/unity-cli/reference/editor-project-commands) for current Hub installations. The [release API](https://services.api.unity.com/unity/editor/release/v1/releases?version=6000.7.0f1) lists Windows Mono and Linux Mono as installable modules for the Apple Silicon editor. The native macOS player comes with the editor. Use the official [Hub migration guide](https://docs.unity.com/en-us/unity-cli/reference/migrate-hub-cli) if the standalone command is missing. Run `./scripts/verify-bootstrap` with the project closed. It imports twice, compares every GUID and checks the generated scene before compiling and testing. Then run the live MCP check separately.

## Sources

- [Unity 6.7 LTS Announcement (2026-12-09)](https://unity.com/blog/unity-6.7-lts-is-now-available)
- [Unity 6.7.0f1 Release Notes](https://unity.com/releases/editor/whats-new/6000.7.0f1)
- [Unity 6 Support Lifecycle](https://unity.com/releases/unity-6/support)
- [Unity Hub Linux Install — ARM64 Editor Limitation](https://docs.unity.com/en-us/hub/install-hub-linux)
- [GameCI Unity Builder Documentation](https://game.ci/docs/github/builder/)
- [GameCI Unity Test Runner Documentation](https://game.ci/docs/github/test-runner/)
- [GitHub Docs: About Git LFS Billing](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)
- [GitHub Docs: About Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
- [CoplayDev MCP for Unity (MIT)](https://github.com/CoplayDev/unity-mcp/blob/beta/LICENSE)

## Assumptions

- Paul's annual Unity-related revenue/funding remains well below Unity Personal's $200,000 USD threshold.
- Paul will configure `UNITY_EMAIL`, `UNITY_PASSWORD`, and (if needed by GameCI v4/v6 Personal activation) `UNITY_LICENSE` as GitHub repository secrets before enabling live Unity-tier CI checks.

## Open Questions

- Does GameCI `unity-builder@v6.0.1` + `unity-test-runner@v4.4.1` activate Unity `6000.7.0f1` Personal smoothly on the first CI run, or does it require a fresh `.ulf` generated with Unity `6000.7.0f1`? (To be verified on first push after Paul sets secrets.)

## Confidence

**High** for Unity 6.7 LTS version, GameCI `6000.7.0f1` Docker image availability, GitHub LFS/Releases quotas, and Action commit SHAs (all verified live on 2026-12-12). **Medium** for live GameCI Personal-license activation on `6000.7.0f1` until tested on the first real CI run.
