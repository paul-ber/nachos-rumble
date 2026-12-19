# Nachos Rumble 2

**Gate 2 is approved. Art direction, 4 launch maps, 6 character turnarounds, and the 3D asset pipeline are locked.** Development now targets a clean **single-map vertical slice (`Barrio Doble`)** on protected `main` with a fast-forward `release` branch.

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
  - Twenty-two curated local agent skills installed under `.agents/skills/` (documented in [`.agents/skills/UPSTREAM_SKILLS.md`](../.agents/skills/UPSTREAM_SKILLS.md)).
  - Sixty approved concept PNGs committed under `assets-src/concept-art/` (Git LFS + [`assets/manifest.yaml`](../assets/manifest.yaml)).

## Open Draft PRs (Blocked on First Mac Unity Import)

| PR | Scope | Status |
| --- | --- | --- |
| `#5` (`feat/editor-bootstrap`) | Mac Unity 6.7 setup script, `Microsoft.Unity.Analyzers` pin, `.meta` bootstrap | Open draft on `main` (needs live Mac Unity import verification) |
| `#2` (`feat/ci-bootstrap`) | Fast-tier CI, Unity CI, CodeQL, draft release workflow | Open draft on `main` (needs `.meta` files from `#5` and Unity CI secrets; workflows also need `develop` -> `main` update) |

Superseded Plaza Sprint prototype PRs (`#7`, `#9`) are closed.

## Next Vertical-Slice Milestones (`Barrio Doble`)

Run two parallel tracks to reach a playable, dressed vertical slice of Map 1 before scaling to Maps 2 to 4:

1. **Track A (Unity Gameplay on Mac):**
   - Run `./scripts/bootstrap-unity-project` on macOS with Unity 6.7 LTS (`6000.7.0f1`) so Unity generates deterministic `.meta` files and `Bootstrap.unity`.
   - Build a metric graybox of **`Barrio Doble`** from [`plan01_barrio_doble_nuketown.png`](../assets-src/concept-art/maps/plan01_barrio_doble_nuketown.png) (`45m x 32m`, `3m` floors, `1.1m` street cover, Level 2 balconies and skybridge, Level 3 roofs).
   - Playtest movement, over-the-shoulder third-person and first-person cameras, basic hitscan shooting, and bots in graybox before final art dressing.
2. **Track B (3D Assets on Windows RTX 5070 PC + Blender `5.2 LTS`):**
   - Pilot 1 prop end-to-end: `prop01_favela_pickup_truck.png` -> ComfyUI 3D + PBR -> Blender low-poly cleanup -> Unity scale check.
   - Batch the next 3 approved hero props (`market_stall`, `mezcal_barrel_cover`, `container_with_ramp`).
   - Pilot 2 playable fighters: `00_male_sombrero` then `02_catrina` (ComfyUI 3D -> Blender cleanup + Rigify Unity Humanoid rig).
   - Script the reusable **Favela Modular Building Kit** in headless Blender Python (stucco walls, arches, stairs, balconies, striped awnings, flagstone trimsheets).
3. **Dress and Scale:**
   - Replace `Barrio Doble` graybox blocks with the modular kit, 4 hero props, and URP golden sun / cool indigo shadow / canyon haze lighting matching `map01`.
   - Reuse the validated kit to build `Mirador Mezcal`, `El Barco Dorado`, and `Mercado Puerto`, then wire online multiplayer (`Netcode for GameObjects` + Relay).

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

## Assumptions

- Initial Unity `.meta` generation runs on macOS Apple Silicon; bulk AI 3D mesh generation runs on the Windows RTX 5070 PC.

## Open Questions

- Exact URP lighting values and spawn mask count for `Barrio Doble` will be locked during the first playable Mac graybox test.

## Confidence

High (95%) for repository state, locked visual targets, and license hygiene. Live Unity Editor import and rendered frame rates remain to be measured on macOS.
