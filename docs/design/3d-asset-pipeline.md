# 3D Asset Pipeline

This document records the zero-cost, EU-compliant production workflow for converting approved 2D concept art into game-ready 3D characters, hero props, and modular map kits for Nachos Rumble 2.

Every tool and model listed here complies with [`ADR-0011`](../adr/0011-content-generation-3d-and-2d.md) and the repository's hard license rules: permanent €0 budget, commercial use allowed, EU territorial validity (France), and legal redistribution in a public Git repository.

## Routing Rule

Pick the 3D production path by asset type:

- **Characters, weapons, and sculptural hero props** (fighters, pickup truck, delivery van, market stall, barrel cluster, open shipping container with ramp): run the local ComfyUI image-to-3D pipeline on a Windows NVIDIA RTX 5070 (12 GB VRAM) PC, followed by Blender `5.2 LTS` cleanup and export.
- **Modular architecture, streets, and geometric map blocks** (favela stucco walls, arches, stone staircases, balconies, roof parapets, timber skybridges, flagstone ground tiles): generate directly at exact Unity meter scale with headless Blender Python (`bpy` / `bmesh`) scripts and CC0 / procedural PBR textures (Material Maker, Poly Haven, or ambientCG).

## Stage 1: RTX 5070 ComfyUI Pipeline (Characters and Hero Props)

Install **ComfyUI-Easy-Install** on Windows, then install these open-source ComfyUI workflow packs:

- Geometry: `https://github.com/pixelartistry/PixelArtistry-Direct3D-V3`
- Watertight remeshing: `https://github.com/pixelartistry/PixelArtistry-Watertight-Meshes`
- PBR texturing: `https://github.com/pixelartistry/PixelArtistry-UltraTex`

Run each asset through five stages:

1. **Input Reference (Approved Concept PNG):**
   - Feed an isolated concept image from `assets-src/concept-art/` (neutral mid-gray backdrop, >= 15% margin, uncropped silhouette).
   - Single front or 3/4 views work directly with `VecShape -> Direct3D-V3`; use the saved 7-view turnarounds in `assets-src/concept-art/characters/` to check backs and side details during Blender cleanup.
2. **Coarse Shape (`VecShape` INT8):**
   - Peaks at ~4.8 GB VRAM and outputs a closed base mesh.
   - Use **Microsoft TRELLIS.2** (MIT) when an asset has thin open cloth or hollow container openings that require open surfaces.
3. **Geometry Refinement (`Direct3D-V3` `1024^3` INT8 or `Hi3D v1.0`):**
   - Sharpens silhouette and volume from the coarse base mesh.
   - Run a one-time A/B check on the first pilot asset (`prop01_favela_pickup_truck.png` or `00_male_sombrero/front.png`) comparing `Direct3D-V3` against `Hi3D v1.0` (`https://github.com/hi3d-official/Hi3Dv1.0`, ~7.5 GB VRAM). Verify exact model weight license terms before committing outputs, pick the cleaner model, and freeze it for the project.
4. **Watertight Remesh and UVs (`WTiVo` at `1536` resolution):**
   - Uses the 8 GB+ tier from `PixelArtistry-Watertight-Meshes` to remove hidden internal double-shells and output a closed mesh with clean UVs.
5. **PBR Texturing (`UltraTex` with Compliant Apache-2.0 Weights):**
   - Configure texturing with strictly commercially cleared, EU-valid weights (for example **Apache-2.0 `FLUX.2 [klein] 4B`** or **`Qwen-Image`**, per [`ADR-0011`](../adr/0011-content-generation-3d-and-2d.md)).
   - **Never use `FLUX.2 [klein] 9B` or `FLUX.2 [dev]`** (non-commercial license) and **never use Tencent Hunyuan models** (explicitly exclude the EU).
   - Output neutral-lit Albedo, Metallic/Smoothness, and Roughness maps at `1024` or `2048` resolution.

### First Vertical-Slice Smoke Tests (Before Batching)

Validate the full pipeline on two pilot assets before batching:

1. **Pilot Prop:** `assets-src/concept-art/props/prop01_favela_pickup_truck.png` -> ComfyUI 3D + PBR -> Blender decimate to `1,500` to `3,000` tris -> metric length `4.8m` -> floor pivot -> `.glb` / `.fbx` export -> Unity scale and lighting check.
2. **Pilot Character:** `assets-src/concept-art/characters/00_male_sombrero/front.png` -> ComfyUI 3D + PBR -> Blender decimate to `8,000` to `15,000` tris -> Rigify Humanoid rig -> Unity playtest.

## Stage 2: Blender `5.2 LTS` Cleanup, Retopology, and Rigging

Every mesh passes through deterministic cleanup in **Blender `5.2 LTS`** (GPLv3 tool; exported assets are 100% author-owned):

- **Mesh hygiene:** `Merge by Distance`, recalculate outside normals, apply transforms (`scale = 1, 1, 1`), place pivot at bottom-center on `Y = 0` / `Z = 0` floor, and verify real-world metric dimensions.
- **Low-poly decimation & LODs:** Retopologize with Blender QuadriFlow or **Instant Meshes** (BSD-3-Clause) to hit the low-poly budgets in [`art-direction.md`](art-direction.md), bake 1K/2K PBR maps from the high-detail pass, and export `LOD0` / `LOD1` / `LOD2`.
- **Character rigging:** Rig fighters with built-in **Blender Rigify** mapped to **Unity Humanoid** (`com.unity.animation.rigging` + Playables API per [`ADR-0007`](../adr/0007-animation-pipeline.md)). Keep raw high-poly `.blend` masters in `assets-src/heavy-masters/` (gitignored) so Git LFS stays lightweight.
- **Strict exclusions:** Never commit Mixamo files, Unity Asset Store packages, or Tencent Hunyuan / HY-Motion outputs (EU-excluded).

## Stage 3: Modular Favela Architecture Kit (Blender Python)

Do not push whole buildings through image-to-3D. Author reusable modular pieces with headless Blender Python (`blender --background --python`) scripts so floor heights (`3.0m`), doorway clearances (`2.2m x 1.2m`), stairs, and colliders snap cleanly on Unity's meter grid:

- Walls and corner piers (weathered terracotta, faded teal, warm ochre stucco).
- Arched ground-floor passages, stone staircases, balcony slabs, and simple wood/steel railings.
- Striped canvas shade awnings, timber skybridges, rooftop water tanks, and flagstone/teak ground tiles.
- Author tileable painterly matte PBR materials in **Material Maker `1.8`** (MIT, text-diffable `.ptex` sources) or audited **CC0** packs (Poly Haven / ambientCG).

## Stage 4: Optional Apple Silicon Mac Fallback

When the RTX 5070 PC is unavailable, run these EU-valid local Mac fallbacks (per [`ADR-0011`](../adr/0011-content-generation-3d-and-2d.md)):

| Stage | RTX 5070 (12 GB, Windows CUDA) | Apple Silicon Mac (MLX / MPS) |
| --- | --- | --- |
| 2D Concept / Decals | ComfyUI (`FLUX.2 [klein] 4B` / `Qwen-Image`, Apache-2.0) | `mflux` (`FLUX.2 [klein] 4B` / `FLUX.1 [schnell]`, MIT + Apache-2.0) |
| Image-to-3D Mesh | `VecShape` + `Direct3D-V3` (or `TRELLIS.2` MIT) | **Microsoft TRELLIS.2** (MIT) via free HF ZeroGPU Space (5 min/day cap) or local **TripoSR** (MIT) |
| Retopo, UVs, Rigging | Blender `5.2 LTS` + Instant Meshes + Rigify | Blender `5.2 LTS` (native `arm64` Metal) + Instant Meshes + Rigify |
| PBR Texturing | ComfyUI `UltraTex` (Apache-2.0 weights) | **Material Maker `1.8`** (MIT) + Blender Cycles PBR Bake + Krita |

## Stage 5: Repo Import and Manifest Gate

Every committed binary under `game/Assets/` or `assets-src/` must follow [`.agents/skills/import-asset/SKILL.md`](../../.agents/skills/import-asset/SKILL.md):

1. Track binary files in Git LFS (`.gitattributes`).
2. Add a complete provenance entry with SHA-256 hash to [`assets/manifest.yaml`](../../assets/manifest.yaml) (`commercial_use: true`, `eu_valid: true`, `redistributable_public_repo: true`).
3. Run `./scripts/asset-hygiene` and `./scripts/lint` before committing.

## Sources

- [`docs/adr/0011-content-generation-3d-and-2d.md`](../adr/0011-content-generation-3d-and-2d.md)
- [`docs/adr/0007-animation-pipeline.md`](../adr/0007-animation-pipeline.md)
- [`docs/design/art-direction.md`](art-direction.md)
- [`.agents/skills/game-art-image-gen/SKILL.md`](../../.agents/skills/game-art-image-gen/SKILL.md)
- [`.agents/skills/import-asset/SKILL.md`](../../.agents/skills/import-asset/SKILL.md)

## Assumptions

- Primary 3D mesh generation runs on a local Windows RTX 5070 (12 GB VRAM) PC; Unity 6.7 LTS editing and playtesting run on macOS Apple Silicon.
- Both machines stay synced through `paul-ber/nachos-rumble` via Git and Git LFS.

## Open Questions

- Whether `Direct3D-V3` or `Hi3D v1.0` produces cleaner low-poly-ready silhouettes for our faceted props will be decided during the `prop01_favela_pickup_truck.png` pilot run.

## Confidence

High (90%) for license compliance, Blender Python modular workflow, and Rigify/Unity handoff. Exact ComfyUI VRAM timings on the RTX 5070 will be confirmed during the first pilot run.
