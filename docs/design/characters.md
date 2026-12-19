# Character Roster (Approved Concepts)

Nachos Rumble 2 features an expressive, SSX-inspired Mexican fighter roster designed for instant silhouette readability across sunlit favela streets, steel catwalks, and coastal decks. All six fighters below have complete 7-view turnaround sheets (`front`, `front_left_45`, `left`, `back`, `right`, `front_right_45`, `top`, plus combined `turnaround_7view.png`) committed under [`assets-src/concept-art/characters/`](../../assets-src/concept-art/characters/).

## Approved Roster

| ID | Folder | Silhouette Role | Reference Sheet | Priority |
| --- | --- | --- | --- | --- |
| `00` | `00_male_sombrero` | Wide-brimmed golden-trimmed sombrero, turquoise embroidered shirt, crimson-teal scarf, denim overalls, shell belt and thigh holster | [`turnaround_7view.png`](../../assets-src/concept-art/characters/00_male_sombrero/turnaround_7view.png) | **Vertical Slice Lead (Pilot 1)** |
| `02` | `02_catrina` | Agile Catrina streetwear fighter with sharp contrast silhouette and high-mobility posture | [`turnaround_7view.png`](../../assets-src/concept-art/characters/02_catrina/turnaround_7view.png) | **Vertical Slice Lead (Pilot 2)** |
| `01` | `01_luchadora` | Athletic luchadora brawler with bold mask silhouette and vivid contrast | [`turnaround_7view.png`](../../assets-src/concept-art/characters/01_luchadora/turnaround_7view.png) | Phase 2 Roster |
| `03` | `03_adelita` | Desert revolutionary fighter silhouette with bandolier and layered sash | [`turnaround_7view.png`](../../assets-src/concept-art/characters/03_adelita/turnaround_7view.png) | Phase 2 Roster |
| `04` | `04_charra` | Stylized charra sharpshooter with structured jacket and brimmed hat profile | [`turnaround_7view.png`](../../assets-src/concept-art/characters/04_charra/turnaround_7view.png) | Phase 2 Roster |
| `05` | `05_runner` | Lightweight street-runner silhouette tuned for fast flanking visibility | [`turnaround_7view.png`](../../assets-src/concept-art/characters/05_runner/turnaround_7view.png) | Phase 2 Roster |

## Shared 3D Character Production Contract

- **Standard gameplay height:** `1.80m` (sombreros and hats sit outside the standard capsule collider and do not expand head hitboxes).
- **Target triangle count:** `8,000` to `15,000` triangles at `LOD0`, `4,000` to `6,000` at `LOD1`, `1,500` to `2,500` at `LOD2`.
- **UVs & textures:** Single `2048x2048` (or `1024x1024`) URP PBR atlas per character (Albedo, Metallic/Smoothness packed, Normal, AO) with neutral unlit albedo so scene sunlight and cool slate shadows drive the look.
- **Rigging & animation:** Clean A-pose / T-pose export rigged with **Blender Rigify** mapped to **Unity Humanoid** + `com.unity.animation.rigging` and Playables API (per [`ADR-0007`](../adr/0007-animation-pipeline.md)).
- **Camera compatibility:**
  - Third-person over-the-shoulder view frames the character from behind (`back.png` silhouette clarity is mandatory).
  - First-person view renders dedicated clean weapon/arm presentation while hiding the local head mesh.

## Production Order

1. **Pilot 1 (`00_male_sombrero`):** Run `front.png` through the 3D asset pipeline ([`3d-asset-pipeline.md`](3d-asset-pipeline.md)), clean topology and UVs in Blender `5.2 LTS`, rig with Rigify for Unity Humanoid, and replace the legacy prototype mesh in Unity.
2. **Pilot 2 (`02_catrina`):** Repeat the validated pipeline so two distinct silhouettes exist for team and bot testing in `Barrio Doble`.
3. **Roster Batch (`01`, `03`, `04`, `05`):** Batch the remaining four fighters once Pilots 1 and 2 pass live Unity playtesting and frame-rate checks.

## Sources

- Approved turnaround assets in [`assets-src/concept-art/characters/`](../../assets-src/concept-art/characters/)
- [`docs/design/art-direction.md`](art-direction.md)
- [`docs/design/3d-asset-pipeline.md`](3d-asset-pipeline.md)
- [`docs/adr/0007-animation-pipeline.md`](../adr/0007-animation-pipeline.md)

## Assumptions

- All six fighters share one common Unity Humanoid skeleton and locomotion clip set so animations retarget cleanly across the full roster.

## Open Questions

- Whether wide sombreros require minor aim-down-sights camera offset tweaks in over-the-shoulder third-person mode will be verified during `Barrio Doble` playtesting with `00_male_sombrero`.

## Confidence

High (95%) for visual silhouettes and turnaround coverage. Final rigged mesh topology and animation retargeting remain to be tested in Unity.
