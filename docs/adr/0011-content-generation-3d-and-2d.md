# ADR-0011: Zero-Cost 3D Modeling, Rigging, Texture & 2D Content Pipeline

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

Nachos Rumble 2 is an agent-built multiplayer Unity 6.7 LTS (`6000.7.0f1`, URP) shooter developed on an Apple Silicon Mac in France (EU) with a permanent €0 budget and a public GitHub monorepo. To ship cohesive stylized characters, weapons, arena props, PBR materials, HUD icons, and promotional 2D art without paid asset packs or subscriptions, we need a reproducible, agent-scriptable content pipeline covering:

1. **3D mesh generation, cleanup, retopology, UVs, LODs, and PBR baking.**
2. **Character and weapon rigging** compatible with Unity Humanoid retargeting and `com.unity.animation.rigging` (ADR-0007).
3. **2D art, concept sheets, UI sprites, and PBR textures** generated or authored locally on Apple Silicon unified memory (16 GB / 24 GB / 32+ GB Macs) or sourced from CC0 libraries.

The 2025–2026 generative 3D/2D ecosystem has major legal and hardware traps: Tencent's Hunyuan3D excludes the European Union, several "open-weight" models (FLUX.2 `[dev]`, FLUX.2 `[klein]` 9B) are strictly non-commercial, leading open 3D generators (TRELLIS.2, PartCrafter, UniRig) target NVIDIA CUDA GPUs upstream rather than Apple Silicon MPS, and hosted 3D free tiers (Meshy, Tripo) restrict downloads, enforce public visibility, or exhibit conflicting license pages.

## Decision Criteria

1. **EU territorial & commercial validity:** Every model and tool must legally permit commercial game development from France (EU). Models with EU territorial exclusions are automatically disqualified.
2. **Public-repository redistribution:** All committed game assets (`.glb`, `.fbx`, `.png`, `.tga`, `.exr`, `.svg`) must be legally redistributable in a public GitHub repo with clear ownership (preferring user-owned outputs, CC0, MIT, or Apache-2.0).
3. **Permanent €0 cost:** Zero subscriptions, zero payment methods, zero converting trials; any cloud free tier must have a hard cap and a documented fallback.
4. **Apple Silicon Mac feasibility (no NVIDIA CUDA required):** Core daily authoring and 2D/texture generation must run natively on macOS Apple Silicon (MLX/MPS/CPU); CUDA-only 3D models may only be used via zero-cost hosted demos (e.g., Hugging Face Spaces ZeroGPU) or verified community MPS ports.
5. **Agent scriptability & Git LFS discipline:** Prefer headless CLI tools (`blender --background --python`, `mflux`, Material Maker CLI) over click-only GUIs, and keep raw high-poly masters out of Git LFS (10 GiB/month GitHub Free cap, per ADR-0001).

## Options Evaluated

### 1. 3D Mesh Generation (Open Models vs Hosted Free Tiers)

| Option | Verified License (Dec 2026) | Commercial Use | EU Valid | Apple Silicon Support | Free-Tier / Quota Terms | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| **Microsoft TRELLIS & TRELLIS.2** | **MIT** for model & most code ([TRELLIS](https://github.com/microsoft/TRELLIS/blob/main/README.md), [TRELLIS.2](https://github.com/microsoft/TRELLIS.2/blob/main/README.md)) | Yes | Yes | **Upstream CUDA-only** (Linux + NVIDIA ≥24 GB VRAM); open unmerged Apple Silicon MPS/Metal [PR #175](https://github.com/microsoft/TRELLIS.2/pull/175) & community ports like [trellis-silicon](https://github.com/sanchez-kim/trellis-silicon) | **Recommended via [Hugging Face Space](https://huggingface.co/spaces/microsoft/TRELLIS.2)** on ZeroGPU (**5 min/day** free authenticated GPU quota; [ZeroGPU Docs](https://huggingface.co/docs/hub/main/spaces-zerogpu)) | **Recommended** (primary AI 3D generator via HF Space; test MPS port locally) |
| **TripoSR** | **MIT** code & pretrained weights ([GitHub](https://github.com/VAST-AI-Research/TripoSR)) | Yes | Yes | Unofficial MPS/CPU feasible (no official Apple Silicon claim upstream) | Local €0 | **Secondary** (fast local blockouts/silhouettes) |
| **InstantMesh** | **Apache-2.0** repository ([GitHub](https://github.com/TencentARC/InstantMesh); verify sub-model terms) | Yes (repo) | Yes | No official Apple Silicon/MPS support documented | Local / HF Space | **Secondary** (lower priority than TRELLIS.2) |
| **PartCrafter** | **MIT** repo ([GitHub](https://github.com/wgsxm/PartCrafter), [LICENSE](https://github.com/wgsxm/PartCrafter/blob/main/LICENSE)); downloads separate RMBG model | Yes (check RMBG terms) | Yes | **CUDA 12.4 / NVIDIA H20** documented; no official MPS | Local (needs CUDA) / Space | **Watchlist** (promising multi-part generation once MPS/ZeroGPU matures) |
| **SF3D & SPAR3D** | **Stability AI Community License** ([SF3D LICENSE](https://github.com/Stability-AI/stable-fast-3d/blob/main/LICENSE.md), [SPAR3D](https://github.com/Stability-AI/stable-point-aware-3d)): free <$1M/yr revenue, requires commercial registration & attribution, gated HF weights | Conditional (<$1M + registration) | Yes | CUDA-first | Gated HF access | **Rejected** (unnecessary registration/revenue threshold when MIT TRELLIS.2 exists) |
| **Tencent Hunyuan3D 2.0 / 2.1** | Tencent Community License **explicitly excludes the European Union, United Kingdom, and South Korea** ([Hunyuan3D-2 LICENSE](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/main/LICENSE), [Hunyuan3D-2.1 LICENSE](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE)). Newer 2.5/3.0 weights lack verified EU-permissive open licenses ([2.5 paper](https://arxiv.org/abs/2506.16504)) | N/A in EU | **NO (EU Excluded)** | N/A | N/A | **HARD REJECT** |
| **Meshy (Free Tier)** | **CC BY 4.0** for Free outputs ([Free Plan](https://help.meshy.ai/en/articles/15696428-what-is-included-on-the-free-plan)); **ownership contradiction**: [Terms of Use](https://www.meshy.ai/terms-of-use) say Meshy owns Free-plan IP while [pricing docs](https://docs.meshy.ai/en/webapp/pricing) say "You own the output"; outputs are **public** | Yes (CC BY 4.0 with attribution) | Yes | Web app (any OS) | **100 credits/mo** (resets 1st of month 00:00 UTC); capped at **10 untextured Meshy 6 Lite downloads/mo** (no textured or Meshy 6/7/T2.5 downloads) | **Rejected for production** (severe download cap, untextured-only, ownership contradiction) |
| **Tripo (Free Tier)** | **License conflict**: [Nov 13, 2026 Terms §5.2.1](https://www.tripo3d.ai/terms) & [Legal Center](https://studio.tripo3d.ai/sitehost-legal/legal-center/) make Free outputs **public by default under CC0 1.0** (irrevocable even if deleted), while [Pricing Docs](https://www.tripo3d.ai/product-doc/studio/getting-started/pricing-credits) still claim Tripo owns IP and requires attribution | Yes (public CC0 per Nov 2026 Terms, but doc conflict) | Yes | Web app (any OS) | **200 credits/mo**, no credit card, **H2.5 export only** | **Fallback Only** (only if TRELLIS.2 ZeroGPU quota is exhausted; document attribution defensively until Tripo reconciles docs) |

### 2. 3D Cleanup, Retopology, UVs, LODs, Baking & Agent Automation

| Tool | Verified License (Dec 2026) | Output Ownership | Apple Silicon Mac Support | Verdict |
| --- | --- | --- | --- | --- |
| **Blender `5.2 LTS` / `5.3`** (CLI `--background --python` + built-in QuadriFlow / Voxel Remesh / UV Smart Project / Cycles PBR Bake) | **GPLv3** ([Blender Releases](https://www.blender.org/releases/), [5.2 LTS](https://www.blender.org/releases/5-2/)) | **100% user-owned** — Blender's GPL does not taint `.blend`, `.glb`, `.fbx`, or baked textures ([Blender License FAQ](https://www.blender.org/about/license/)) | **Native macOS `arm64`** with Metal | **Recommended** (canonical 3D asset processor; pin `5.2 LTS` for stability) |
| **Instant Meshes** | **BSD-3-Clause-style** (plus enhancement-licensing note for shared forks) ([LICENSE.txt](https://github.com/wjakob/instant-meshes/blob/master/LICENSE.txt)) | **100% user-owned** | macOS build / CLI-scriptable | **Recommended** (fast automated quad retopology on raw AI meshes before Blender UV/LOD pass) |
| **Blender MCP (`ahujasid/mcp-for-blender`)** | **GPL-3.0-or-later** for `v2.4.0+` (versions `<=2.3.4` were MIT) ([GitHub](https://github.com/ahujasid/mcp-for-blender), [LICENSE](https://github.com/ahujasid/mcp-for-blender/blob/main/LICENSE)) | Local dev tool only (not shipped in game); outputs remain user-owned | macOS compatible (local socket bridge to Blender) | **Optional Dev Tool** (great for interactive agent prototyping; deterministic CI/batch work uses `blender --background --python` scripts) |

### 3. Character & Weapon Rigging

| Option | Verified License (Dec 2026) | Commercial & Public-Repo Safe | Apple Silicon Mac Support | Verdict |
| --- | --- | --- | --- | --- |
| **Blender Rigify (built-in)** + Unity Humanoid retargeting | **GPLv3** (tool) / **User-owned** (rigged meshes & exported `.fbx`/`.glb`) | **Yes** | **Native macOS `arm64`** | **Recommended** (primary humanoid and weapon rigging) |
| **MPFB2 (MakeHuman Plugin for Blender 2)** | **GPLv3** plugin code + **CC0 1.0** bundled base meshes/core assets ([MPFB2 LICENSE](https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md), [MakeHuman License Overview](https://www.makehumancommunity.org/about/license.html)) | **Yes** (core assets only; audit any third-party community packs) | **Native via Blender `arm64`** | **Recommended** (rapid CC0-clean humanoid base meshes pre-rigged for Rigify/Unity Humanoid) |
| **UniRig (VAST-AI-Research)** | **MIT** top-level repo ([GitHub](https://github.com/VAST-AI-Research/UniRig), [LICENSE](https://github.com/VAST-AI-Research/UniRig/blob/main/LICENSE)), with a **GPLv3** Michelangelo subcomponent ([subcomponent LICENSE](https://github.com/VAST-AI-Research/UniRig/blob/main/src/model/michelangelo/LICENSE)) | Yes (EU-valid; outputs usable commercially) | **CUDA-only upstream** (requires NVIDIA GPU ≥8 GB VRAM; no MPS path documented) | **Secondary / Cloud-Only** (usable via free HF Space for quirky non-humanoid props, not a local Mac dependency) |

### 4. Local 2D Art & Texture Generation Models (Apple Silicon Mac)

| Model | Verified License (Dec 2026) | Commercial & EU Valid | Apple Silicon (`mflux` / ComfyUI) | Verdict |
| --- | --- | --- | --- | --- |
| **FLUX.2 `[klein]` 4B / 4B Base** (Jan 2026) | **Apache-2.0** ([BFL FLUX.2 Repo](https://github.com/black-forest-labs/flux2)) | **Yes** | **Excellent** — 4B parameters fits comfortably even on 16 GB Apple Silicon Macs via `mflux` | **Recommended** (primary fast local 2D/concept/icon model) |
| **FLUX.1 `[schnell]`** | **Apache-2.0** ([Hugging Face](https://huggingface.co/black-forest-labs/FLUX.1-schnell)) | **Yes** | **Strong** — mature 4-step generation in `mflux` (`q4` on 16 GB, `q6` on 24 GB) | **Recommended** (proven Apache-2.0 workhorse) |
| **Tongyi-MAI Z-Image-Turbo** (Nov 2025, 6B) | **Apache-2.0** ([Hugging Face](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo), [Report](https://zimage.net/Z_Image_Report.pdf)) | **Yes** | **Strong** — 6B parameters runs well on 16–24 GB Macs | **Recommended** (fast stylized 2D & texture base option) |
| **Qwen-Image & Qwen-Image-Edit** (Aug 2025) | **Apache-2.0** ([Qwen-Image](https://huggingface.co/Qwen/Qwen-Image), [Qwen-Image-Edit](https://huggingface.co/Qwen/Qwen-Image-Edit)) | **Yes** | Heavy (best on 24–36+ GB Macs or quantized/SSD-streamed) | **Recommended** (best for text-bearing decals, posters, signage, and image-to-image edits) |
| **FLUX.2 `[dev]` & FLUX.2 `[klein]` 9B** | **FLUX Non-Commercial License** ([BFL FLUX.2 Repo](https://github.com/black-forest-labs/flux2)) | **No** | N/A | **HARD REJECT** (non-commercial) |
| **Stable Diffusion 3.5 (Large/Medium)** | **Stability AI Community License** (<$1M/yr revenue + registration; [SD 3.5 Card](https://huggingface.co/stabilityai/stable-diffusion-3.5-large), [Licensing](https://stability.ai/license)) | Conditional | Supported | **Rejected** (unnecessary threshold when Apache-2.0 FLUX/Z-Image/Qwen-Image exist) |
| **SDXL 1.0** | **CreativeML Open RAIL++-M** ([Model Card](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0)) | Yes (with use-based restrictions) | Supported | **Legacy Fallback Only** (superseded by Apache-2.0 2025–2026 models) |

### 5. Local Apple Silicon Inference Runners & Unified Memory Sizing

| Runner | Verified License | Apple Silicon Backend | Unified Memory Guidance (`mflux` Auto-Quantization, [mflux docs](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/common/README.md)) | Verdict |
| --- | --- | --- | --- | --- |
| **`mflux`** | **MIT** ([GitHub](https://github.com/mflux-community/mflux)) | **Native Apple MLX** (CLI-first, zero GUI overhead) | **16 GB Mac:** `q4` (great for FLUX.2 Klein 4B, Z-Image-Turbo 6B, FLUX.1 schnell; large models drop quantization or use SSD streaming)<br>**24 GB Mac:** `q6` (smooth for all recommended models including Qwen-Image)<br>**36+ GB Mac:** `q8` (`bf16` at 64 GB+) | **Recommended** (primary agent-scriptable CLI runner) |
| **ComfyUI** | **GPL-3.0** ([GitHub](https://github.com/Comfy-Org/ComfyUI); outputs not GPL-tainted) | PyTorch **MPS** on macOS ([README](https://github.com/Comfy-Org/ComfyUI/blob/main/README.md)) | Needs 16 GB minimum (with `--lowvram`/quantized GGUF); 24–32+ GB comfortable for multi-node ControlNet/tiling graphs | **Recommended** (for seamless PBR texture-tiling & ControlNet workflows) |
| **Draw Things** | Free Mac App Store app with optional paid IAP/cloud ([App Store](https://apps.apple.com/us/app/draw-things-offline-ai-art/id6444050820?platform=mac), [Apple Std EULA](https://www.apple.com/legal/internet-services/itunes/dev/stdeula/)) | Native Metal / CoreML (offline local mode) | Excellent memory efficiency on 16 GB Macs | **Optional GUI** (local-only mode; never use paid cloud; model license still governs outputs) |

### 6. Procedural PBR, 2D Authoring & CC0 Asset Libraries

| Tool / Library | Verified License (Dec 2026) | Commercial & Public-Repo Safe | Apple Silicon Mac Support | Verdict |
| --- | --- | --- | --- | --- |
| **Material Maker `1.8`** (Oct 25, 2026) | **MIT** ([Releases](https://github.com/RodZill4/material-maker/releases), [LICENSE](https://github.com/RodZill4/material-maker/blob/master/LICENSE.md)) | **Yes** (outputs user-owned) | macOS native app + `.ptex` JSON node graphs | **Recommended** (primary procedural PBR generator; text-diffable `.ptex` source files!) |
| **Krita** | **GPLv3** — artwork is 100% creator-owned ([Krita License](https://krita.org/en/about/license/)) | **Yes** | macOS native | **Recommended** (hand-painted textures, decals, concept art) |
| **GIMP 3** | **GPLv3+** — edited images are creator-owned ([GIMP FAQ](https://www.gimp.org/docs/userfaq.html)) | **Yes** | macOS native | **Recommended** (channel packing: Metallic/Smoothness/AO, batch image cleanup) |
| **Inkscape** | **GPL** — drawings are creator-owned ([Inkscape License](https://inkscapesoftware.org/about/license/)) | **Yes** (check embedded fonts) | macOS native + CLI (`inkscape --export-type=png`) | **Recommended** (crisp vector HUD icons, crosshairs, logos -> SVG/PNG) |
| **Poly Haven** | **CC0 1.0** for all textures, HDRIs, and 3D models ([License](https://polyhaven.com/license)) | **Yes** (no attribution required) | Web / API download | **Recommended** (skyboxes/HDRIs, base PBR materials, arena props) |
| **ambientCG** | **CC0 1.0** for all PBR materials ([License](https://docs.ambientcg.com/license/)) | **Yes** (no attribution required) | Web download | **Recommended** (tiling arena PBR materials) |
| **Kenney** | **CC0 1.0** ([Support](https://kenney.nl/support)) | **Yes** (no attribution required) | Web download | **Recommended** (UI icon baselines, prototyping meshes) |

## Recommendation

Adopt a **hybrid CC0 + procedural + Apache-2.0/MIT local-first pipeline** anchored on **Blender `5.2 LTS` CLI**, **Material Maker `1.8`**, and **`mflux` (Apple MLX)**:

1. **3D Mesh & Prop Pipeline:**
   - **Start with CC0 / procedural baselines:** Pull environment props from **Poly Haven** / **Kenney** (CC0) and author hard-surface arena geometry and weapons directly via **Blender `5.2 LTS`** Python scripts (`blender --background --python`) or interactive sessions (optionally assisted by `ahujasid/mcp-for-blender`).
   - **AI 3D concept-to-mesh (when needed):** Generate clean orthographic reference images locally with **`mflux`** (`FLUX.2 [klein] 4B` or `FLUX.1 [schnell]`, Apache-2.0), then feed them into **Microsoft TRELLIS.2 (MIT)** via its free [Hugging Face Space](https://huggingface.co/spaces/microsoft/TRELLIS.2) (ZeroGPU 5 min/day free quota) or a verified local Apple Silicon MPS port.
   - **Mandatory game-ready cleanup pass:** Every AI-generated or raw high-poly mesh runs through **Instant Meshes** (BSD-3-Clause) or Blender's **QuadriFlow**, followed by a deterministic Blender CLI script that normalizes scale/pivot, generates UVs, bakes URP PBR maps (Albedo, Normal, Metallic/Smoothness packed, AO), creates `LOD0`/`LOD1`/`LOD2`, and exports clean `.glb`/`.fbx` into `game/Assets/`.
   - **Hard exclusions:** Strictly ban **Tencent Hunyuan3D** (EU territorial exclusion) and **Meshy Free** (untextured 10-model cap + IP contradiction). Keep **Tripo Free** strictly as an emergency fallback until its pricing docs align with its Nov 2026 CC0 Terms.

2. **Rigging Pipeline:**
   - Generate clean CC0 humanoid base characters with **MPFB2** (CC0 core assets) and rig all characters/weapons using **Blender Rigify** (built-in), exporting directly to Unity Humanoid + `com.unity.animation.rigging` (ADR-0007).
   - Do not depend on **UniRig** locally (CUDA-only upstream); use it only opportunistically via hosted Spaces for irregular non-humanoid meshes.

3. **Textures & 2D Art Pipeline:**
   - **PBR materials:** Author procedural materials in **Material Maker `1.8`** (MIT; commit lightweight `.ptex` node graphs to git and export URP-packed PNGs) supplemented by **Poly Haven** and **ambientCG** (CC0).
   - **2D art, icons, decals, and UI:** Generate concept sheets and stylized illustrations locally on Apple Silicon using **`mflux`** (MIT) with strictly **Apache-2.0** weights (**FLUX.2 `[klein]` 4B**, **FLUX.1 `[schnell]`**, **Z-Image-Turbo**, or **Qwen-Image** for typography/edits), then refine in **Krita** / **GIMP 3** / **Inkscape**.
   - **Hard exclusions:** Strictly ban **FLUX.2 `[dev]`** and **FLUX.2 `[klein]` 9B** (non-commercial) and avoid **SD 3.5 / SF3D / SPAR3D** (Stability AI Community License registration/revenue overhead).

4. **Git LFS & Attribution Hygiene:**
   - Never commit raw multi-hundred-MB `.blend` sculpts or uncompressed 4K source layers to Git LFS; store compact game-ready `.glb`/`.fbx` meshes, `.ptex`/`.svg` sources, and appropriately sized URP textures (512–2048 px) to stay well within GitHub Free's 10 GiB/month LFS cap.
   - Record every third-party CC0/MIT/Apache-2.0 source and model provenance in `THIRD_PARTY_NOTICES.md` and validate asset hygiene in CI (`scripts/asset-hygiene`).

## Free-Tier Limits, Licenses & Quota Safeguards

| Service / Tool | License | Commercial Use | EU Valid | Public-Repo Redistributable | Free-Tier Limits, Quota Tracking & Safeguards |
| --- | --- | --- | --- | --- | --- |
| Hugging Face Spaces ZeroGPU (TRELLIS.2 MIT) | Platform ToS + MIT model | Yes | Yes | Yes (generated meshes) | **5 min/day** GPU quota per free authenticated account (resets 24h after first use; 2 min unauthenticated; [ZeroGPU Docs](https://huggingface.co/docs/hub/main/spaces-zerogpu)). Hard cap, no credit card. Fallback: local Blender/CC0/TripoSR. |
| `mflux` + FLUX.2 `[klein]` 4B / FLUX.1 `[schnell]` / Z-Image-Turbo / Qwen-Image | MIT (runner) + Apache-2.0 (weights) | Yes | Yes | Yes (generated 2D art/textures) | **100% local on Apple Silicon**, €0, unlimited. Auto-quantization (`q4` @ 16 GB, `q6` @ 24 GB, `q8` @ 36+ GB) prevents OOM. |
| Blender `5.2 LTS` / `5.3` + Rigify + MPFB2 | GPLv3 (tools) + CC0 (MPFB2 core) / User-owned (outputs) | Yes | Yes | Yes | **100% local on Apple Silicon**, €0, unlimited. |
| Instant Meshes | BSD-3-Clause-style | Yes | Yes | Yes (retopologized meshes) | **100% local**, €0, unlimited. |
| Material Maker `1.8`, Krita, GIMP 3, Inkscape | MIT / GPLv3 (tools) / User-owned (outputs) | Yes | Yes | Yes | **100% local**, €0, unlimited. |
| Poly Haven, ambientCG, Kenney | CC0 1.0 | Yes | Yes | Yes | Unlimited free downloads, €0, no attribution required (credited voluntarily). |
| Tripo Free (Emergency Fallback Only) | Public CC0 1.0 per Nov 2026 Terms (doc conflict noted) | Yes (public) | Yes | Yes (public outputs) | **200 credits/mo**, no credit card, H2.5 export only. Track usage in account dashboard; never enter a payment method. |

## Consequences & Risks

- **Positive:** Permanent €0 budget with zero payment methods; 100% EU-legal and commercially cleared; fully public-repo redistributable; runs natively on Apple Silicon Macs without needing an NVIDIA GPU for daily 2D/texture/Blender/rigging work; text-diffable `.ptex`, `.svg`, and Blender Python scripts fit an agent-driven monorepo.
- **Risks & Mitigations:**
  - *Apple Silicon 3D AI hardware gap & ZeroGPU safeguards:* Upstream TRELLIS.2, PartCrafter, and UniRig require CUDA (and PartCrafter bundles `RMBG-1.4`, which is `CC-BY-NC-4.0` and must be swapped out before any commercial use). Mitigation: run TRELLIS.2 on Hugging Face Spaces ZeroGPU (**5 min/day** hard-capped authenticated free quota, zero payment method). **Quota tracking:** verify the Space's remaining daily ZeroGPU badge before invoking, ban automated agent loops against ZeroGPU, and log every kept output in `assets/manifest.yaml`. **Output/data terms:** public HF Spaces process inputs on hosted infrastructure and may cache/expose session data—submit only public-safe concept prompts/images, and never upload private data. Rely on Blender `5.2 LTS` procedural scripting + CC0 libraries + MPFB2/Rigify for bulk assets so daily progress never depends on cloud quotas.
  - *16 GB Mac unified memory ceiling for large image models:* Qwen-Image and unquantized FLUX models can pressure 16 GB Macs. Mitigation: default to `FLUX.2 [klein]` 4B (`q4`) or `Z-Image-Turbo` 6B on 16 GB machines, reserving `Qwen-Image` (`q6`/SSD-streamed) for text-heavy decals.
  - *AI mesh topology quality:* Raw AI meshes have messy triangles and poor UVs that hurt frame rate and WebGL bundle size. Mitigation: enforce the automated Instant Meshes / QuadriFlow + Blender LOD/bake CLI pass before any mesh enters `game/Assets/`.

## Sources

- [Microsoft TRELLIS Repository (MIT)](https://github.com/microsoft/TRELLIS/blob/main/README.md)
- [Microsoft TRELLIS.2 Repository (MIT & CUDA Requirements)](https://github.com/microsoft/TRELLIS.2/blob/main/README.md)
- [Microsoft TRELLIS.2 Open Apple Silicon MPS/Metal PR #175](https://github.com/microsoft/TRELLIS.2/pull/175)
- [Community Apple Silicon Port (`trellis-silicon`)](https://github.com/sanchez-kim/trellis-silicon)
- [Microsoft TRELLIS.2 Hugging Face Space](https://huggingface.co/spaces/microsoft/TRELLIS.2)
- [Hugging Face Spaces ZeroGPU Quota Documentation](https://huggingface.co/docs/hub/main/spaces-zerogpu)
- [TripoSR Official Repository (MIT)](https://github.com/VAST-AI-Research/TripoSR)
- [InstantMesh Official Repository (Apache-2.0)](https://github.com/TencentARC/InstantMesh)
- [PartCrafter Official Repository (MIT)](https://github.com/wgsxm/PartCrafter)
- [Stable Fast 3D License (Stability AI Community License)](https://github.com/Stability-AI/stable-fast-3d/blob/main/LICENSE.md)
- [Stable Point Aware 3D (SPAR3D) Repository](https://github.com/Stability-AI/stable-point-aware-3d)
- [Tencent Hunyuan3D-2.0 License (EU/UK/KR Exclusion)](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/main/LICENSE)
- [Tencent Hunyuan3D-2.1 License (EU/UK/KR Exclusion)](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE)
- [Hunyuan3D 2.5 Research Paper](https://arxiv.org/abs/2506.16504)
- [Meshy Free Plan Details](https://help.meshy.ai/en/articles/15696428-what-is-included-on-the-free-plan)
- [Meshy Pricing & Licensing Docs](https://docs.meshy.ai/en/webapp/pricing)
- [Meshy Terms of Use](https://www.meshy.ai/terms-of-use)
- [Tripo Pricing & Credits Docs](https://www.tripo3d.ai/product-doc/studio/getting-started/pricing-credits)
- [Tripo Terms of User Agreement (Updated Nov 13, 2026)](https://www.tripo3d.ai/terms)
- [Tripo Legal Center (CC0 1.0 Free Outputs)](https://studio.tripo3d.ai/sitehost-legal/legal-center/)
- [Blender Releases (`5.2 LTS` & `5.3`)](https://www.blender.org/releases/)
- [Blender `5.2 LTS` Release Page](https://www.blender.org/releases/5-2/)
- [Blender License FAQ (User-Owned Outputs)](https://www.blender.org/about/license/)
- [Instant Meshes License (BSD-3-Clause-style)](https://github.com/wjakob/instant-meshes/blob/master/LICENSE.txt)
- [`ahujasid/mcp-for-blender` Repository (GPL-3.0-or-later `>=2.4.0`, MIT `<=2.3.4`)](https://github.com/ahujasid/mcp-for-blender)
- [MPFB2 License (GPLv3 Code + CC0 Core Assets)](https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md)
- [MakeHuman Community License Overview](https://www.makehumancommunity.org/about/license.html)
- [VAST-AI-Research UniRig Repository (MIT + CUDA Requirement)](https://github.com/VAST-AI-Research/UniRig)
- [UniRig Michelangelo Subcomponent License (GPLv3)](https://github.com/VAST-AI-Research/UniRig/blob/main/src/model/michelangelo/LICENSE)
- [Black Forest Labs FLUX.2 Repository & License Table](https://github.com/black-forest-labs/flux2)
- [Black Forest Labs FLUX.1 `[schnell]` (Apache-2.0)](https://huggingface.co/black-forest-labs/FLUX.1-schnell)
- [Qwen-Image (Apache-2.0)](https://huggingface.co/Qwen/Qwen-Image)
- [Qwen-Image-Edit (Apache-2.0)](https://huggingface.co/Qwen/Qwen-Image-Edit)
- [Tongyi-MAI Z-Image-Turbo (Apache-2.0)](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo)
- [SDXL 1.0 Model Card (CreativeML Open RAIL++-M)](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0)
- [Stable Diffusion 3.5 Large Model Card (Stability AI Community License)](https://huggingface.co/stabilityai/stable-diffusion-3.5-large)
- [`mflux` Repository (MIT, Apple MLX)](https://github.com/mflux-community/mflux)
- [`mflux` Auto-Quantization & Memory Documentation](https://github.com/mflux-community/mflux/blob/main/src/mflux/models/common/README.md)
- [ComfyUI Repository (GPL-3.0, macOS Apple Silicon)](https://github.com/Comfy-Org/ComfyUI)
- [Draw Things Mac App Store Listing](https://apps.apple.com/us/app/draw-things-offline-ai-art/id6444050820?platform=mac)
- [Material Maker Releases (`v1.8`, MIT)](https://github.com/RodZill4/material-maker/releases)
- [Krita License Page (GPLv3, Creator-Owned Artwork)](https://krita.org/en/about/license/)
- [GIMP User FAQ (GPLv3+, Creator-Owned Images)](https://www.gimp.org/docs/userfaq.html)
- [Inkscape Licensing Page (GPL, Creator-Owned Drawings)](https://inkscapesoftware.org/about/license/)
- [Poly Haven License (CC0)](https://polyhaven.com/license)
- [ambientCG License (CC0)](https://docs.ambientcg.com/license/)
- [Kenney Support & CC0 License](https://kenney.nl/support)

## Assumptions

- The project targets a clean, stylized low-to-mid-poly visual aesthetic (fitting URP desktop and potential future WebGL builds), which plays directly to Material Maker procedural PBR, Blender hard-surface scripting, and 512–2048 px textures rather than multi-gigabyte photogrammetry scans.
- Developers run an Apple Silicon Mac with at least 16 GB unified memory (with 24–36+ GB enabling higher `mflux` quantization and faster ComfyUI/Blender workflows).
- All generated and third-party assets pass through `scripts/asset-hygiene` before merging to enforce file-size caps, Git LFS rules, and license provenance.

## Open Questions

- Will Microsoft merge [TRELLIS.2 PR #175](https://github.com/microsoft/TRELLIS.2/pull/175) for official Apple Silicon MPS support, allowing us to drop the Hugging Face ZeroGPU dependency for local 3D generation?
- Should we standardize on `.glb` (glTF 2.0 via Unity's `com.unity.cloud.gltfast` or Blender FBX export) as the canonical interchange format between Blender `5.2 LTS` and Unity 6.7 LTS?
- What exact unified memory tier (16 GB vs 24 GB vs 36+ GB) is on the primary development Mac so we can pin default `mflux` quantization flags in `scripts/gen-image`?

## Confidence

**High (90%)** — All licenses, EU territorial exclusions (Hunyuan3D), free-tier limits/conflicts (Meshy, Tripo, Hugging Face ZeroGPU), Blender `5.2 LTS`/`5.3` and Material Maker `1.8` releases, Apache-2.0 2D model availability (`FLUX.2 [klein]` 4B, `FLUX.1 [schnell]`, `Z-Image-Turbo`, `Qwen-Image`), and `mflux` Apple Silicon memory tiers are verified from primary December 2026 sources. Confidence is capped at 90% because Apple Silicon MPS support for TRELLIS.2 remains an unmerged upstream PR and hosted free-tier policies can shift without notice.
