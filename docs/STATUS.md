# Nachos Rumble 2

**Gate 2 is approved. Art direction, 4 launch maps, 6 character turnarounds, the 3D asset pipeline, and the `El Barco Dorado` headless Blender 3D blueprint are locked.** Development now targets a clean first playable 3D map vertical slice (`El Barco Dorado` in Blender `5.2 LTS` -> Unity `6.7 LTS` URP) on protected `main` with a fast-forward `release` branch.

## Completed

- **Repository & Branching:** Protected `main` (pull requests required, repo admin bypass enabled) plus fast-forward `release` branch (`develop` retired). Release manifest, release notes workflow (`#10`), local git identity hooks, Gitleaks, CSharpier, and Git LFS manifest checks are active.
- **Architecture & Planning:** Approved [Gate 1 vision](00-intent/vision.md), [12 ADRs](adr/), [Gate 2 design packet](design/gate-2-packet.md), [roadmap](roadmap.md), and [task backlog](backlog-index.md).
- **Engine-Free Core Simulation (Merged on `main`):**
  - Assembly boundaries (`Simulation`, `Presentation`, `Net`) with static dependency checks (`#3`).
  - Deterministic 60 Hz `SimulationClock` with frame-rate replay tests (`#4`).
  - Deterministic `PlayerMovement` covering run, sprint, crouch, air steering, jump buffer, and ledge grace (`#6`).
- **Visual Direction & Concept Pack (Locked):**
  - Frozen Mexican hillside favela low-poly art bible: [`docs/design/art-direction.md`](design/art-direction.md).
  - Four CoD-inspired multi-level arenas (`Barrio Doble`, `Mirador Mezcal`, `El Barco Dorado`, `Mercado Puerto`) with vistas and top-down tactical radar plans: [`docs/design/maps.md`](design/maps.md).
  - Six approved fighter 7-view turnarounds (`00_male_sombrero` through `05_runner`): [`docs/design/characters.md`](design/characters.md).
  - EU-compliant RTX 5070 ComfyUI + Blender `5.2 LTS` 3D pipeline: [`docs/design/3d-asset-pipeline.md`](design/3d-asset-pipeline.md).
  - Headless Blender `5.2 LTS` 3D blueprint for **Map 3: El Barco Dorado** (`37` modular `.fbx` meshes, `7` procedural PBR materials, `159` placed instances): [`docs/design/el-barco-dorado-3d-plan.md`](design/el-barco-dorado-3d-plan.md) and [`tools/blender/el_barco_dorado/placement.json`](../tools/blender/el_barco_dorado/placement.json).
  - Twenty-two curated local agent skills installed under `.agents/skills/` (documented in [`.agents/skills/UPSTREAM_SKILLS.md`](../.agents/skills/UPSTREAM_SKILLS.md)).
  - Sixty-four approved concept PNGs committed under `assets-src/concept-art/` (Git LFS + [`assets/manifest.yaml`](../assets/manifest.yaml)).

## Open Draft PRs (Blocked on First Mac Unity Import)

| PR | Scope | Status |
| --- | --- | --- |
| `#5` (`feat/editor-bootstrap`) | Mac Unity 6.7 setup script, `Microsoft.Unity.Analyzers` pin, `.meta` bootstrap | Open draft on `main` (needs live Mac Unity import verification) |
| `#2` (`feat/ci-bootstrap`) | Fast-tier CI, Unity CI, CodeQL, draft release workflow | Open draft on `main` (needs `.meta` files from `#5` and Unity CI secrets; workflows also need `develop` -> `main` update) |

Superseded Plaza Sprint prototype PRs (`#7`, `#9`) are closed.

## Next Vertical-Slice Milestones (`El Barco Dorado` First 3D Map)

Run two parallel tracks to reach a playable, dressed 3D vertical slice of `El Barco Dorado` before scaling the shared kit to `Barrio Doble`, `Mirador Mezcal`, and `Mercado Puerto`:

1. **Track A (Headless Blender `5.2 LTS` Map and Props on Mac):**
   - Execute [`docs/design/el-barco-dorado-3d-plan.md`](design/el-barco-dorado-3d-plan.md) through progressive visual gates: Gate 0 (`WP0` 7 procedural PBR materials), Gate 1 (`WP1` 5 pilot props), Gate 2 (`WP2` full yacht hull and sightlines), and Gate 3 (`WP3`, `WP4`, `WP5` in parallel -> `WP6` full assembly).
   - Export `37` `.fbx` meshes and `29` URP Lit PNG texture maps under `game/Assets/Art/Maps/ElBarcoDorado/` and register every binary in `assets/manifest.yaml`.
2. **Track B (Unity `6.7 LTS` Import and Playable Loop on Mac + Organic Fighters on Windows RTX 5070):**
   - Run `./scripts/bootstrap-unity-project` on macOS with Unity `6.7 LTS` (`6000.7.0f1`) so Unity generates deterministic `.meta` files and `Bootstrap.unity`.
   - Build a Unity code-first scene loader from `placement.json`, test movement, cameras, hitscan shooting, and bots on `El Barco Dorado`.
   - Pilot organic playable fighters (`00_male_sombrero`, `02_catrina`) via ComfyUI 3D on Windows RTX 5070 + Blender Rigify Humanoid cleanup.
3. **Scale Across Maps 1, 2, and 4:**
   - Reuse the validated procedural PBR materials, shared props, stairs, railings, and canopies to build `Barrio Doble`, `Mirador Mezcal`, and `Mercado Puerto`, then wire online multiplayer (`Netcode for GameObjects` + Relay).

## Needs Owner Action

1. Activate Unity 6.7 LTS Personal on macOS and run `./scripts/setup-mac.sh` + `./scripts/verify-bootstrap` on PR `#5` (`feat/editor-bootstrap`) to generate and verify initial `.meta` files.
2. Optionally configure `UNITY_LICENSE`, `UNITY_EMAIL`, and `UNITY_PASSWORD` in GitHub Actions secrets before finalizing PR `#2` (`feat/ci-bootstrap`).

## Sources

- [`docs/00-intent/gate-1-packet.md`](00-intent/gate-1-packet.md)
- [`docs/design/gate-2-packet.md`](design/gate-2-packet.md)
- [`docs/design/art-direction.md`](design/art-direction.md)
- [`docs/design/maps.md`](design/maps.md)
- [`docs/design/characters.md`](design/characters.md)
- [`docs/design/3d-asset-pipeline.md`](design/3d-asset-pipeline.md)
- [`docs/design/el-barco-dorado-3d-plan.md`](design/el-barco-dorado-3d-plan.md)

## Assumptions

- Initial Unity `.meta` generation runs on macOS Apple Silicon; bulk AI 3D mesh generation runs on the Windows RTX 5070 PC.

## Open Questions

- Exact URP lighting values and spawn mask count for `Barrio Doble` will be locked during the first playable Mac graybox test.

## Confidence

High (95%) for repository state, locked visual targets, and license hygiene. Live Unity Editor import and rendered frame rates remain to be measured on macOS.
