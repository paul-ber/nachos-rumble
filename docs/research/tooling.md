# Phase 0 Tooling Matrix, Git LFS Quota Strategy & Quality Tests

- **Date:** 2026-12-12
- **Phase:** Phase 0 Step 9 Deliverable
- **Constraints:** Permanent €0 budget, public GitHub monorepo (`paul-ber/nachos-rumble`), Apple Silicon Mac development in France (EU), desktop targets (Windows, macOS, Linux).

## Master Tooling Matrix (December 2026)

Every tool below was verified against primary documentation and license files on **2026-12-12**. Tools that fail EU validity, commercial use at €0, or public-repo redistribution are explicitly marked **Rejected** or **Constrained** so future contributors and agents do not re-introduce them.

### Core Engine, Editor Automation, Dev Quality & CI

| Tool | Version (Dec 2026) | License | Cost | EU Valid | Commercial Use | Public-Repo Redistribution | Free-Tier Terms & Quota Tracking | Apple Silicon Mac Support | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Unity 6.7 LTS** | `6000.7.0f1` (released 2026-12-09) | Unity Software License (Personal) | €0 | Yes | Yes (< US$200k/12mo revenue/funding cap) | N/A (install locally; never commit editor binaries) | Free Personal tier; standard LTS through Dec 2028 ([Unity 6.7 LTS](https://unity.com/blog/unity-6.7-lts-is-now-available), [Support Lifecycle](https://unity.com/releases/unity-6/support)) | Native `arm64` Editor & macOS build support | **Adopted** |
| **CoplayDev MCP for Unity** | `v10.3.0` (released 2026-10-04) | **MIT** ([LICENSE](https://github.com/CoplayDev/unity-mcp/blob/main/LICENSE)) | €0 | Yes | Yes | Yes (UPM package reference in `manifest.json`) | Unlimited local use ([releases](https://github.com/CoplayDev/unity-mcp/releases)) | Native macOS Apple Silicon (runs inside Unity Editor + Python/uv bridge) | **Adopted** |
| **GameCI Actions** (`unity-test-runner` / `unity-builder`) | `v4.4.1` / `v6.0.1` (`cliVersion: v0.1.79`) | **MIT** ([unity-actions](https://github.com/game-ci/unity-actions)) | €0 | Yes | Yes | Yes (SHA-pinned workflows) | Free on GitHub-hosted standard runners for public repos; `unityci/editor:ubuntu-6000.7.0f1-*` verified ([GameCI docs](https://game.ci/docs/github/builder/)) | Runs on `ubuntu-latest` (Linux/Windows builds) and `macos-15` (macOS builds) | **Adopted** |
| **CSharpier** | `1.4.2` | **MIT** ([repo](https://github.com/belav/csharpier), [releases](https://github.com/belav/csharpier/releases)) | €0 | Yes | Yes | Yes (CLI tool; `.csharpierrc.json` committed) | Unlimited local & CI use | Native `arm64` via `.NET 10 SDK` | **Adopted** |
| **Microsoft.Unity.Analyzers** | `1.28.0` | **MIT** ([NuGet](https://www.nuget.org/packages/Microsoft.Unity.Analyzers/1.28.0)) | €0 | Yes | Yes | Yes (NuGet/analyzer reference) | Unlimited | Cross-platform (Roslyn analyzer) | **Adopted** |
| **gitleaks** | `8.30.1` (SHA-256 verified binary in CI) | **MIT** ([repo](https://github.com/gitleaks/gitleaks)) | €0 | Yes | Yes | Yes (run binary directly; avoids paid Action gates) | Unlimited OSS CLI | Native `arm64` via Homebrew | **Adopted** |
| **git-lfs** | `3.8.1` | **MIT** ([releases](https://github.com/git-lfs/git-lfs/releases), [Homebrew](https://formulae.brew.sh/formula/git-lfs.html)) | €0 | Yes | Yes | Yes | Subject to GitHub Free LFS quota: **10 GiB storage / 10 GiB/mo bandwidth** ([GitHub LFS docs](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)) | Native `arm64` via Homebrew | **Adopted** |
| **Steam Audio** (with Unity Built-in Audio) | `v4.8.1` | **Apache-2.0** ([repo](https://github.com/ValveSoftware/steam-audio), [LICENSE](https://github.com/ValveSoftware/steam-audio/blob/master/LICENSE.md)) | €0 | Yes | Yes | Yes (preserve Apache-2.0 NOTICE; prefer scripted fetch) | Unlimited; desktop-only (`#if !UNITY_WEBGL` guard per `docs/adr/0008-audio-stack.md`) | Apple Silicon supported since `4.1.4`, but Unity `4.8.1` macOS `arm64` dylib packaging must be verified on Mac | **Adopted** |

### 3D Modeling, Cleanup, Rigging, Animation & 2D Art

| Tool | Version (Dec 2026) | License | Cost | EU Valid | Commercial Use | Public-Repo Redistribution | Free-Tier Terms & Quota Tracking | Apple Silicon Mac Support | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Blender** (CLI + GUI + Rigify) | `5.2 LTS` (aligned with ADR-0011; `5.3` optional) | **GPL-3.0-or-later** ([COPYING](https://github.com/blender/blender/blob/main/COPYING)) | €0 | Yes | Yes (exported `.glb`/`.fbx` & rigs are user-owned per [GNU GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html#WhatCaseIsOutputGPL)) | Yes (commit game-ready exports + `tools/blender/*.py` scripts; keep heavy `.blend` masters gitignored) | Unlimited local use ([Blender download](https://www.blender.org/download/)) | Native Apple Silicon Metal build | **Adopted** |
| **MCP for Blender** (`ahujasid/mcp-for-blender`, formerly `blender-mcp`) | `v2.4.0+` | **GPL-3.0-or-later** (`v2.4.0+`; `≤2.3.4` was MIT — [repo](https://github.com/ahujasid/mcp-for-blender)) | €0 | Yes | Yes (tool only; outputs user-owned) | Yes (do not vendor GPL addon code into Unity) | Unlimited local use | Native macOS (Python + Blender addon) | **Adopted (optional helper alongside Blender CLI)** |
| **Microsoft TRELLIS.2** | `2.x` (aligned with ADR-0011) | **MIT** ([repo](https://github.com/microsoft/TRELLIS.2)) | €0 | Yes | Yes | Yes (cleaned outputs via Blender) | Free via HF Spaces ZeroGPU (**5 min/day** hard cap, no card; check quota badge, never automate loops, public inputs only) | Upstream requires CUDA (MPS PR `#175` open); use HF ZeroGPU or Blender procedural primary | **Adopted (secondary concept-to-mesh)** |
| **TripoSR / InstantMesh** | Open releases | **MIT** (`TripoSR`) / **Apache-2.0** (`InstantMesh`) | €0 | Yes | Yes | Yes (cleaned outputs via Blender) | Unlimited local execution | Runs on Apple Silicon MPS/CPU for low-detail blockouts | **Adopted (local offline fallback)** |
| **Hunyuan3D-2.1** | `2.1` | Tencent Hunyuan Community License ([LICENSE](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE)) | €0 | **NO (EU, UK, South Korea excluded)** | **No in EU** | **No** | Disqualified by territorial exclusion | N/A | **Rejected** |
| **Adobe Mixamo** | Web service | Adobe General Terms §3.6 ([Terms](https://www.adobe.com/legal/terms-2.html), [Mixamo FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html)) | €0 | Yes | Yes (inside compiled end-use game) | **NO** (Terms prohibit standalone Content File redistribution) | Free Adobe account; incompatible with raw public GitHub asset commits | Web browser | **Rejected for public-repo raw assets** |
| **FLUX.2 `[klein]` 4B & FLUX.1 `[schnell]` (via `mflux`)** | Current (ADR-0011) | **Apache-2.0** weights + **MIT** `mflux` | €0 | Yes | Yes | Yes (generated textures/concepts) | Unlimited local inference | Native Apple Silicon MLX (`FLUX.2 [klein]` 4B `q4` fits 16 GB Macs) | **Adopted (2D concept/texture generation)** |
| **Krita** | Current 5.x | **GPLv3** ([Krita license](https://krita.org/en/about/license/)) | €0 | Yes | Yes (artwork explicitly remains creator's property) | Yes (commit exported PNG/TGA; keep heavy `.kra` masters gitignored) | Unlimited local use | Native macOS build | **Adopted (2D editing/cleanup)** |

### Voice Barks & Sound Effects (Cross-Reference: `docs/adr/0012-content-generation-voice-and-sfx.md`)

| Tool | Version (Dec 2026) | License | Cost | EU Valid | Commercial Use | Public-Repo Redistribution | Free-Tier Terms & Quota Tracking | Apple Silicon Mac Support | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Kokoro-82M** (`mlx-audio` / `kokoro-onnx`) | `v1.0` | **Apache-2.0** weights ([HF](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/README.md)); MIT wrappers ([MLX-Audio](https://github.com/Blaizzy/mlx-audio), [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx/blob/main/LICENSE)) | €0 | Yes | Yes | Yes | Unlimited local inference | **Excellent** (native MLX & ONNX CPU) | Timing baseline only, see [QT-3](../adr/0012-content-generation-voice-and-sfx.md) |
| **Chatterbox** (Resemble AI) | Retired research (Aug 2026) | **MIT** ([GitHub](https://github.com/resemble-ai/chatterbox), [HF](https://huggingface.co/ResembleAI/chatterbox)) | €0 | Yes | Yes (note Perth watermark & no express output-ownership clause) | Yes | Unlimited local inference (unmaintained upstream) | **Good** (official PyTorch MPS example; community MLX/CoreML ports) | **Secondary (Expressive TTS test)** |
| **Orpheus TTS / Nari Labs Dia** | Current open releases | **Apache-2.0** ([Orpheus](https://github.com/canopyai/Orpheus-TTS/blob/main/LICENSE), [Dia](https://github.com/nari-labs/dia/blob/main/README.md)) | €0 | Yes | Yes | Yes | Unlimited local inference | Moderate (1.6B–3B models; test on Mac) | **Secondary (Expressive TTS backup)** |
| **Piper** (`rhasspy/piper` / `OHF-Voice/piper1-gpl`) | Current | MIT (legacy) / GPL-3.0-or-later (`piper1-gpl`); **per-voice licenses** ([guide](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md)) | €0 | Yes | Voice-dependent | Voice-dependent | Unlimited local CPU | **Excellent** (fast ONNX CPU) | **Fallback only (per-voice audit required)** |
| **F5-TTS** | Current | MIT code / **CC-BY-NC-4.0 weights** ([SHARED.md](https://github.com/SWivid/F5-TTS/blob/main/src/f5_tts/infer/SHARED.md)) | €0 | Yes | **No (NC)** | **No** | Disqualified by NC weights | N/A | **Rejected** |
| **ElevenLabs Free Tier** | SaaS | Proprietary Free Tier ([Billing](https://elevenlabs.io/docs/overview/administration/billing), [Use Policy](https://elevenlabs.io/use-policy)) | €0 | Yes | **No** | **No** | Free tier bans commercial use and requires attribution | Cloud | **Rejected** |
| **Kenney Audio & Freesound (`CC0 1.0` only)** | Ongoing | **CC0 1.0** ([Kenney](https://kenney.nl/support), [Freesound FAQ](https://freesound.org/help/faq/)) | €0 | Yes | Yes | Yes (strictly filter out `CC-BY-NC` and avoid `CC-BY`) | Unlimited | Static WAV/OGG | **Adopted (Primary SFX)** |
| **Sonniss GDC Game Audio Bundles** | License v2.0 (2026-08-27) | Sonniss GDC Bundle v2.0 ([license](https://sonniss.com/gdc-bundle-license/)) | €0 | Yes | Yes (finished game only) | **NO** (prohibits public redistribution of sound files) | Incompatible with public repo | N/A | **Rejected** |
| **jsfxr / jfxr + Python DSP** | Current | Apache-2.0 / Unlicense / BSD-3-Clause ([jsfxr](https://github.com/mneubrand/jsfxr/blob/master/LICENSE.txt), [jfxr](https://github.com/ttencate/jfxr)) | €0 | Yes | Yes | Yes (plain-text scripts in `tools/sfx/*.py`) | Unlimited | **Excellent** (Apple Silicon + Linux ARM64) | **Adopted (Primary Procedural SFX)** |
| **Audacity / SoX / FFmpeg** | Current | GPLv3 / GPL+LGPL / LGPL+GPL ([Audacity](https://github.com/audacity/audacity/blob/master/LICENSE.txt), [SoX](https://sourceforge.net/projects/sox/), [FFmpeg](https://ffmpeg.org/legal.html)) | €0 | Yes | Yes (outputs user-owned) | Yes (outputs only) | Unlimited local/CLI | **Excellent** (native `arm64`) | **Adopted (Post-processing)** |
| **Stable Audio Open 1.0** | `1.0` | **Stability AI Community License** ([HF](https://huggingface.co/stabilityai/stable-audio-open-1.0)) | €0 | Yes | Conditional (< $1M + registration + attribution) | Conditional | Disqualified for registration/attribution overhead (aligned with ADR-0011 & ADR-0012) | Partial | **Rejected** |
| **AudioGen / TangoFlux** | Current | **CC-BY-NC-4.0** / **Non-commercial research only** ([AudioGen](https://github.com/facebookresearch/audiocraft/blob/main/model_cards/AUDIOGEN_MODEL_CARD.md), [TangoFlux](https://huggingface.co/declare-lab/TangoFlux)) | €0 | Yes | **No** | **No** | Disqualified by non-commercial weights | N/A | **Rejected** |

## Git LFS Quota Strategy (GitHub Free — Verified Dec 2026)

### Verified GitHub Free Quota Rules

Per [GitHub Docs: About Git LFS Billing](https://docs.github.com/en/billing/concepts/product-billing/git-lfs) (verified 2026-12-12):

- **Included allowance (GitHub Free):** **10 GiB storage** and **10 GiB/month bandwidth**, shared **account-wide** across all public and private repositories owned by `paul-ber`.
- **Fork impact:** Every clone or `git lfs pull` of a fork counts against the **parent repository owner's** monthly bandwidth quota ([usage in forks](https://docs.github.com/en/billing/concepts/product-billing/git-lfs#usage-in-forks)).
- **Overage behavior (no payment method on file):**
  - Exceeding **10 GiB/month bandwidth** disables Git LFS on the account **until the next billing cycle** ([exceeding quota](https://docs.github.com/en/billing/concepts/product-billing/git-lfs#using-more-than-your-included-quota)).
  - Exceeding **10 GiB storage** causes clones to receive pointer files instead of actual binaries and blocks new LFS pushes.

### Concrete Repo Storage Budget (< 2 GiB Hard Cap)

To leave >8 GiB of account-wide headroom (protecting both `paul-ber/nachos-rumble` history churn and any other repos on the account) and ensure even 5 full external clones/month stay comfortably inside the 10 GiB/month bandwidth cap, we enforce a **1.5 GiB working target** and a **2.0 GiB hard alarm**:

| Asset Category | Tracked Extensions | Format / Compression Discipline | Target Budget |
| --- | --- | --- | --- |
| **3D Models & Rigs** | `.glb`, `.fbx` | Game-ready low/mid-poly exports only; stripped unused blendshapes & history | **300 MiB** |
| **Textures & UI Sprites** | `.png`, `.tga`, `.webp` | Max `1024×1024` for props/UI, `2048×2048` hero characters/maps only; lossless PNG-8/PNG-24 optimized | **500 MiB** |
| **SFX & Music Stems** | `.ogg`, `.wav` | Mono OGG Vorbis (Q5–Q6) for ambient/foley/music; trimmed mono 16-bit WAV only for ultra-short transients | **250 MiB** |
| **Voice Barks** | `.ogg` | Mono OGG Vorbis (24–48 kHz, trimmed `< 5 ms` silence, `-14 LUFS`) | **150 MiB** |
| **Fonts, LUTs & Growth Buffer** | `.ttf`, `.otf`, `.exr`, misc | Minimal subsetted fonts; reserve headroom for iterative LFS history | **300 MiB** |
| **Total Working Target** | — | **Hard alarm at 2.0 GiB (`scripts/asset-hygiene`)** | **≤ 1.5 GiB** |

### CI Bandwidth Protection

1. **Fast-tier CI (`.github/workflows/ci-fast.yml`):** Checks out with `lfs: false`. Consumes **0 bytes** of Git LFS bandwidth on every push and PR.
2. **Unity-tier CI (`.github/workflows/ci-unity.yml`):** Checks out with `lfs: false`, computes `sha256` over sorted `git lfs ls-files -l`, restores `.git/lfs/objects` from `actions/cache@v6.1.0` using key `git-lfs-<sha256>` (fallback prefix `git-lfs-`), runs `git lfs checkout` on an exact cache hit, and runs `git lfs pull` **only on a cache miss**. Normal code-only PRs consume **0 bytes** of LFS bandwidth.

### Heavy Masters Exclusion & Procedural-First Rule

- **Never commit raw heavy masters to Git LFS.** High-poly `.blend` sculpts, raw 4K layered `.psd`/`.kra` files, uncompressed 96 kHz multi-track audio sessions, and AI model weights live exclusively under gitignored `assets-src/heavy-masters/` (backed up externally by Paul).
- **Commit compact generators in plain git.** Procedural Blender mesh/cleanup scripts (`tools/blender/*.py`) and procedural Python DSP audio scripts (`tools/sfx/*.py`) are plain text in standard git (kilobytes, zero LFS usage, clean PR diffs). Only their trimmed, game-ready outputs go into `game/Assets/` via LFS.

### Quota Monitoring & Alert Workflow

- **Local pre-push / CI size guard:** `scripts/asset-hygiene` checks total tracked LFS size (`git lfs ls-files -s`) and flags any single file exceeding the per-file cap or total repo LFS approaching **1.5 GiB** (hard fail at **2.0 GiB**).
- **Monthly GitHub account check:** Check `github.com -> Settings -> Billing and licensing -> Usage this month -> Git LFS` at the start and midpoint of each month (or query via `gh api /users/paul-ber/settings/billing/shared-storage` where supported by token scope). If monthly bandwidth exceeds **60% (6 GiB)** before day 20, pause non-essential Unity-tier CI cache invalidations and audit large recent LFS additions.

## Quality Tests Status

> **Environment note:** The Phase 0 bootstrap workspace is a **Linux ARM64** host (`Ubuntu 26.04.1 LTS`, 16 vCPU ARM, 61 GiB RAM, no GPU, no Unity Editor, no Blender). Therefore, all four Apple Silicon / Unity Editor / Blender quality tests are honestly marked **`[blocked — needs Mac]`** until executed on Paul's Apple Silicon Mac.

| Quality Test | Scope | Status | Blocker / Notes |
| --- | --- | --- | --- |
| **QT-1: Taco prop 3D generation + Blender cleanup** | Run `tools/blender/generate_test_taco.py` (and optionally TRELLIS.2 ZeroGPU -> Blender cleanup) via Blender `5.2 LTS` CLI, export `.glb`, verify triangle count & scale in Unity. | `[blocked — needs Mac]` | Requires Apple Silicon Mac with Blender `5.2 LTS`. |
| **QT-2: Character auto-rig + animate** | Build/import placeholder humanoid character (MPFB2/CC0), apply Blender Rigify rig, export idle + run + shoot clip to `.fbx`, verify Unity Humanoid Avatar mapping. | `[blocked — needs Mac]` | Requires Blender `5.2 LTS` + Unity 6.7 LTS Editor on Mac. |
| **QT-3: Apple Silicon MLX/MPS image & voice bark quality** | Run `mflux` (`FLUX.2 [klein]` 4B or `FLUX.1 [schnell]`) and Kokoro-82M (`mlx-audio`) on `"oh that hurts"` and `"I need a goddamn taco"`, post-process to mono OGG via FFmpeg, evaluate comedic punch & latency. | `[blocked — needs Mac]` | Requires Apple Silicon Mac with MLX/MPS unified memory. |
| **QT-4: Unity MCP live Play mode + screenshot** | Start CoplayDev MCP for Unity (`v10.3.0`) in Unity `6000.7.0f1`, read console logs, enter Play mode, capture Game view screenshot, exit Play mode cleanly. | `[blocked — needs Mac]` | Requires Unity 6.7 LTS Editor + Personal license activation on Mac. |

### Ready-to-Run Mac Verification Checklist

Once `./scripts/setup-mac.sh` and `./scripts/bootstrap-unity-project` have succeeded on Paul's Mac, run these four verification steps (or wrap them in `scripts/run-mac-quality-tests`) and record pass/fail evidence back in this table:

1. **QT-1 (Blender 5.2 LTS CLI taco prop test):**
   ```bash
   blender --version
   blender --background --python tools/blender/generate_test_taco.py -- /tmp/nr-qt1-taco.glb
   ```
   Verify `/tmp/nr-qt1-taco.glb` imports into `game/` with clean normals, `< 2,500` tris, `+Y` up, and pivot at base.
2. **QT-2 (Rigify character + animation test):**
   Author or import a clean CC0/MPFB2 humanoid in Blender `5.2 LTS` with Rigify, export `/tmp/nr-qt2-dummy.fbx`, import into Unity 6.7 LTS, set Rig -> `Humanoid`, and confirm zero Avatar mapping errors and clean playback of idle/run clips.
3. **QT-3 (Apple Silicon MLX/MPS voice bark & 2D image test):**
   ```bash
   # Voice bark test via Kokoro-82M (MLX)
   uvx --from mlx-audio python -m mlx_audio.tts.generate \
     --model mlx-community/Kokoro-82M-bf16 \
     --text "Oh that hurts! I need a goddamn taco!" \
     --file_prefix /tmp/nr-qt3-kokoro
   ffmpeg -y -i /tmp/nr-qt3-kokoro_000.wav -ac 1 -ar 48000 -af "silenceremove=1:0:-45dB,loudnorm=I=-14:TP=-1:LRA=7" /tmp/nr-qt3-kokoro.ogg
   # Optional: compare Chatterbox MPS exaggeration=0.8 and FLUX.1-schnell via mflux
   ```
   Use the timing sample only to measure inference time and peak RAM. Follow the [ADR-0012 audition](../adr/0012-content-generation-voice-and-sfx.md) to assess the Mexican accent, clarity and acting in context.
4. **QT-4 (CoplayDev MCP for Unity live session):**
   - Open `game/` in Unity `6000.7.0f1`, start `Window -> MCP for Unity`.
   - From an agent session connected to the MCP server, verify: (a) read Editor console (`0` errors), (b) enter Play mode, (c) capture a screenshot of `Bootstrap.unity`, (d) exit Play mode cleanly.

### Local Linux ARM64 Verification Evidence

Executed locally on the Phase 0 bootstrap host (Linux ARM64, Ubuntu 26.04.1 LTS, 16 vCPU, 61 GiB RAM, no GPU) on **2026-12-12** using standalone user-space binaries (`gitleaks 8.30.1`, `git-lfs 3.8.1`, `.NET SDK 10.0.405`, `csharpier 1.4.2`):

| Check / Test | Command | Status | Observed Evidence |
| --- | --- | --- | --- |
| C# formatting (`format`) | `./scripts/format` | `passed` | `Formatted 8 files in 397ms (0 changed). PASS: CSharpier format clean (8 C# file(s)).` (Caught and fixed read-only cache crash via `--no-cache`.) |
| Fast-tier lint bundle | `./scripts/lint --allow-uninitialized-metas` | `passed` | CSharpier check clean (8 files, 406ms), gitleaks scanned 370 KB with 0 leaks, commit identity verified, asset-hygiene clean (with explicit pre-Unity bootstrap flag), generated-file guard clean. |
| Strict `.meta` guard (negative test) | `./scripts/asset-hygiene` | `passed` | Properly exited non-zero and flagged all 25 uninitialized Unity assets/folders lacking `.meta` files (proving the guardrail is not weakened). |
| Commit identity guard (negative test) | `GIT_AUTHOR_EMAIL=wrong@example.com ./scripts/check-commit-identity --local` | `passed` | Exited non-zero and blocked mismatched email. |
| Generated Unity YAML guard (negative test) | `./scripts/check-generated-files game/Assets/Scenes/Bootstrap.unity` | `passed` | Exited non-zero and blocked direct edit to generated scene. |
| Unlisted binary manifest guard (negative test) | `touch assets-src/unlisted-test.png && ./scripts/asset-hygiene --allow-uninitialized-metas` | `passed` | Exited non-zero (`Binary asset missing from assets/manifest.yaml`); temporary fixture removed. |
| Secret scanner (negative test) | `gitleaks dir --no-banner --redact /tmp/fake-secret-test.txt` | `passed` | Detected 1 synthetic GitHub token in 3.95ms and exited non-zero; temporary fixture removed. |
| Smoke harness stub | `./scripts/smoke` | `passed` | `PASS (STUB — Phase 0): smoke harness wired; full headless server + bot match activates in M1.` |
| Unity headless compile check | `./scripts/compile` | `blocked` | Clean non-zero exit with explicit Linux ARM64 blocker diagnostic (`Unity Editor does not support Linux ARM64`). |
| Repo skills trigger check | YAML front-matter audit across `.agents/skills/*/SKILL.md` | `passed` | Verified all 6 skills (`add-console-command`, `cut-release`, `import-asset`, `unity-verify`, `write-adr`, `write-feature-design`) have valid `name` and `description` front-matter. |
| Procedural SFX synthesis sanity test | `python3 tools/sfx/generate_test_gunshot.py /tmp/phase0-gunshot-test.wav` | `passed` | Synthesized 44.1 kHz mono 16-bit WAV (0.45s, 19,845 samples, `peak=0.970`, `rms=0.148`); temporary file removed after check. |
| QT-1..QT-4 (Blender taco, rig/animate, Kokoro TTS, Unity MCP live) | See Mac Verification Checklist above | `blocked` | Requires Apple Silicon Mac with Blender, Unity 6.7 LTS + Personal license, and MPS/MLX hardware. |

## Sources

- [Unity 6.7 LTS Announcement (2026-12-09)](https://unity.com/blog/unity-6.7-lts-is-now-available)
- [Unity 6 Support Lifecycle](https://unity.com/releases/unity-6/support)
- [CoplayDev MCP for Unity License (MIT)](https://github.com/CoplayDev/unity-mcp/blob/main/LICENSE)
- [CoplayDev MCP for Unity Releases (v10.3.0)](https://github.com/CoplayDev/unity-mcp/releases)
- [GameCI Unity Actions (MIT)](https://github.com/game-ci/unity-actions)
- [GameCI Unity Builder Documentation](https://game.ci/docs/github/builder/)
- [CSharpier Releases (v1.4.2, MIT)](https://github.com/belav/csharpier/releases)
- [Microsoft.Unity.Analyzers 1.28.0 (MIT)](https://www.nuget.org/packages/Microsoft.Unity.Analyzers/1.28.0)
- [gitleaks Repository (MIT)](https://github.com/gitleaks/gitleaks)
- [gitleaks Issue #2058 (v8.30.1 tag/release note)](https://github.com/gitleaks/gitleaks/issues/2058)
- [git-lfs Releases (v3.8.1, MIT)](https://github.com/git-lfs/git-lfs/releases)
- [GitHub Docs: About Git LFS Billing (10 GiB storage/bandwidth, forks, overage)](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)
- [Blender Downloads (5.3.0, Apple Silicon)](https://www.blender.org/download/)
- [Blender License (GPL-3.0-or-later)](https://github.com/blender/blender/blob/main/COPYING)
- [ahujasid/mcp-for-blender (GPL-3.0-or-later v2.4.0+)](https://github.com/ahujasid/mcp-for-blender)
- [Microsoft TRELLIS README (MIT)](https://github.com/microsoft/TRELLIS/blob/main/README.md)
- [TripoSG License (MIT) & README](https://github.com/VAST-AI-Research/TripoSG/blob/main/LICENSE)
- [Tencent Hunyuan3D-2.1 License (EU/UK/KR excluded)](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE)
- [Adobe Mixamo FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html)
- [Adobe General Terms §3.6 (No standalone Content File redistribution)](https://www.adobe.com/legal/terms-2.html)
- [FLUX.1-schnell Model Card (Apache-2.0)](https://huggingface.co/black-forest-labs/FLUX.1-schnell)
- [Krita License (GPLv3, artwork user-owned)](https://krita.org/en/about/license/)
- [Steam Audio Repository (Apache-2.0)](https://github.com/ValveSoftware/steam-audio)
- [Kokoro-82M Model Card (Apache-2.0)](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/README.md)
- [MLX-Audio Repository](https://github.com/Blaizzy/mlx-audio)
- [Resemble AI Chatterbox (MIT, retired Aug 2026)](https://github.com/resemble-ai/chatterbox)
- [ElevenLabs Billing Documentation & Prohibited Use Policy](https://elevenlabs.io/use-policy)
- [Kenney CC0 Support](https://kenney.nl/support)
- [Freesound FAQ](https://freesound.org/help/faq/)
- [Sonniss GDC Game Audio Bundle License v2.0](https://sonniss.com/gdc-bundle-license/)
- [Stable Audio Open 1.0 Model Card](https://huggingface.co/stabilityai/stable-audio-open-1.0)

## Assumptions

- `paul-ber` stays on GitHub Free without adding a payment method for Git LFS data packs, making the 10 GiB storage / 10 GiB/month bandwidth ceiling a hard operational boundary.
- Heavy raw source masters in `assets-src/heavy-masters/` are backed up externally by Paul (for example, external drive or private cloud backup outside GitHub).
- The owner supplied development Mac specifications privately. Verify actual memory use during the quality tests.

## Open Questions

- Does Steam Audio `v4.8.1`'s Unity package include native macOS `arm64` dylibs out of the box, or will we build them from Apache-2.0 source during Mac bootstrap?
- Will `paul-ber` enable `gitleaks` via Homebrew/container image or pin the latest GitHub Release binary if `v8.30.1` lacks prebuilt release tarballs?

## Confidence

**High** for all December 2026 tool versions, licenses, EU territorial validity, public-repo redistribution boundaries, and GitHub Free LFS quota rules (all verified directly from primary sources on 2026-12-12). **Medium** for local Apple Silicon runtime performance and subjective output quality of QT-1 through QT-4 until executed live on Paul's Mac.
