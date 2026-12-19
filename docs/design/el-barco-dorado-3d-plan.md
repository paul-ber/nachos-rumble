# El Barco Dorado 3D Production Plan (Blender 5.2)

This document locks the headless Blender `5.2 LTS` (`bpy`) 3D production plan for **Map 3: El Barco Dorado** (coastal Mexican cruiser yacht arena). The pipeline builds **37 modular meshes** and **7 shared procedural PBR texture sets** across **7 work packages (`WP0` to `WP6`)**, totaling **77,642 LOD0 triangles** across **159 placed instances** and **at most 9 runtime materials** for Unity `6.7 LTS` URP (`6000.7.0f1`).

Every mesh and PBR texture map is generated deterministically in Blender `5.2 LTS` with zero external paid textures, zero Asset Store packages, and zero AI texture generators.

---

## 1. Global Coordinate System, Grid, and Unity Export Contract

### 1.1 Coordinate Frame and Gameplay Metrics
- **Blender Source Frame:** Right-handed, Z-Up, `1.0` unit = `1.0` meter (`scene.unit_settings.scale_length = 1.0`).
- **Ship Origin `(0.0, 0.0, 0.0)`:** Center of the Main Deck floor (`Z = 0.0m`).
- **Axes:** `+X` = East (Bow / `SPAWN B`), `-X` = West (Stern / `SPAWN A`), `+Y` = North (`NORTH DECK`), `-Y` = South (`SOUTH DECK`), `+Z` = Up.
- **Hull Footprint:** `52.0m` length (`X: -26.0m` to `+26.0m`) by `20.0m` beam (`Y: -10.0m` to `+10.0m`).
- **Modular Grid:** `2.0m` primary architectural module (`4.0m` standard walkway, railing, and tunnel spans) and `0.5m` secondary snap increment. Every structural wall, floor edge, and stair foot aligns to `0.5m`.
- **Vertical Elevations:**
  - Waterline (`arch_water_plane`): `Z = -1.80m` (`1.80m` hull freeboard above sea level).
  - Below-Deck Engine Room floor: `Z = -3.00m`; ceiling soffit: `Z = -0.30m` (`2.70m` clear headroom; `0.30m` Main Deck slab).
  - Main Deck (`SPAWN A`, Midship, `SPAWN B`): `Z = 0.00m`.
  - Level 2 (`AFT BALCONY`, `NORTH DECK`, `SOUTH DECK`, `BOW TERRACE`, `BRIDGE` floor): `Z = +3.00m` (`2.70m` clear soffit beneath overhangs).
  - Bow Bridge cabin roof / Pilot Wheelhouse base: `Z = +6.00m` (wheelhouse crown `Z = +7.20m`).
  - Radar Mast and Radome peak: `Z = +10.50m`.
- **Player and Traversal Metrics (1:1 Real Scale):**
  - Player height: `1.80m`; eye height: `1.65m`; capsule diameter: `0.70m`.
  - Waist cover: `1.10m` (`1.05m` to `1.15m` range).
  - Head-glitch cover: `1.40m` (`1.35m` to `1.45m` range); crouch-clear full cover: `1.50m` to `1.80m`.
  - Exterior stairs (`3.00m` rise): `15` steps, `0.20m` rise x `0.30m` tread (`4.50m` horizontal run, `33.7` deg slope). Playable without jumping.
  - Hatch stair (`3.00m` rise): `15` steps, `0.20m` rise x `0.28m` tread (`4.20m` horizontal run, `35.5` deg slope). Playable without jumping, with open sky above the `6.0m` hatch cutout and a `1.80m` bottom landing at the East Engine Room portal.
  - Doorways and bulkhead portals: minimum `1.80m` wide x `2.30m` tall.
  - Vertical ladder shafts (Stern and Bow): `1.20m x 1.20m` clear deck hatch cutout; ladder width `0.60m`; `10` rungs at `0.30m` spacing; `0.18m` wall standoff.

### 1.2 Unity 6.7 LTS URP Export Format and Settings
- **Chosen Export Format:** Binary **`.fbx`** via `bx_export.py` preset `"unity"`.
- **Reason:** `game/Packages/manifest.json` ships Unity `6.7 LTS` (`6000.7.0f1`) + URP `17.7.0` with no third-party glTF package installed. Binary `.fbx` imports natively, keeps `1.0` scale and `(0, 0, 0)` rotation on static meshes, and auto-builds Unity `LODGroup` hierarchies from `Name_LOD0` / `Name_LOD1`.
- **Exact `bx_export.py` Invocation:**
  ```python
  bxe.export(
      out_fbx_path,
      "unity",
      objects=export_objs,
      embed_textures=False,
      path_mode="RELATIVE",
      mesh_smooth_type="FACE",
      use_tspace=True,
  )
  ```
  - Preset `"unity"` locks `apply_scale_options="FBX_SCALE_ALL"`, `bake_space_transform=True`, `axis_forward="-Z"`, `axis_up="Y"`, `apply_unit_scale=True`, `use_mesh_modifiers=True`, `object_types={"MESH", "EMPTY"}`, `bake_anim=False`, and `add_leaf_bones=False`.
  - Setting `embed_textures=False` avoids duplicating the 7 shared texture sets into 37 separate `.fbx` files, keeping committed Git LFS size under `40 MiB`.
- **Blender-to-Unity Transform Mapping (`placement.json` -> Unity Editor Importer):**
  - Position: `unityPos = Vector3(blenderX, blenderZ, blenderY)` (`+X` stays East, `+Y` becomes Up, `+Z` becomes North).
  - Rotation: `unityEulerY = -blenderRotZDeg` (converts right-handed CCW yaw to left-handed CW yaw).
  - Scale: always `(1.0, 1.0, 1.0)` applied in Blender before export.
- **Custom Normals Contract:** Run `HS.game_version(ob, micro_segments=1)` (Weighted Normal followed by Triangulate with `keep_custom_normals=True`) before export. Export with `mesh_smooth_type="FACE"` and `use_tspace=True`.
- **URP Lit Texture Packing Rule:** Unity FBX import ignores Blender Principled Metallic and Roughness links. `WP0` exports external shared PNGs matching `bxe.extra_maps(..., engine="unity")`:
  - `<mat>_Albedo.png`: 8-bit RGB, **sRGB ON** in Unity.
  - `<mat>_MetallicSmoothness.png`: 8-bit RGBA, **sRGB OFF (Linear)**. `R=G=B` = Metallic (`0` or `255`, binary mask), `A` = Smoothness (`1.0 - Roughness`). Bind to URP Lit `Metallic Map` with `Smoothness Source = Metallic Alpha`.
  - `<mat>_Normal.png`: 8-bit RGB OpenGL tangent space (`+X, +Y, +Z`), Unity Texture Type = **Normal map** (`sRGB OFF`).
  - `<mat>_AO.png`: 8-bit Grayscale, **sRGB OFF (Linear)**. Bind to URP Lit `Occlusion Map` (`Strength = 0.65` architecture, `0.80` props).
  - `MAT_TrimAtlas_Barco_Emission.png`: 8-bit RGB, **sRGB ON**. Black everywhere except the Engine Room warm amber lamp swatch.
- **Texel Density and UV Channels:**
  - Architecture and decks (`WP2`, `WP3`, `WP4`): **`256 px/m`** (`1024x1024` tileables span `4.0m x 4.0m`).
  - Hero props and trim details (`WP1`, Bridge sunburst, geometric bands): **`512 px/m`** (`2048x2048` trim atlas covers `4.0m x 4.0m` equivalent).
  - `UVMap` (Channel 0): texture UVs, axis-aligned (plank grain and horizontal bands along `+U`), minimum `8 px` padding on atlas islands.
  - `UVMap_Light` (Channel 1): non-overlapping lightmap UVs (margin `0.02`) for Unity Baked or Mixed GI.
- **Pivot and Collider Naming Convention:**
  - Props (`WP1`, cover units): pivot at bottom-center on floor `(0, 0, 0)`, front facing `-Y` in Blender (`bxe.ground()`).
  - Grid architecture (`WP2`, `WP3`, `WP4`): pivot at floor grid origin `(0, 0, 0)` (west-inner corner for repeating `4m` modules; floor center for symmetrical shells).
  - Colliders: exported inside the same `.fbx` as child meshes using `UBX_<AssetId>_##` (8-vertex axis-aligned boxes), `UCX_<AssetId>_##` (convex hulls, max `64` vertices), and `UCX_<AssetId>_RAMP` (6-vertex smooth stair wedges). A Unity `AssetImportEnforcer.cs` postprocessor rule strips `MeshRenderer` and `MeshFilter` from `UBX_` and `UCX_` children and attaches native `BoxCollider` or convex `MeshCollider` components.

---

## 2. Shared Procedural PBR Material and Trim Sheet Specification (`WP0`)

All 7 materials build procedurally in Blender `5.2 LTS` (`materials.blend`) with zero external images. Every dielectric albedo stays within sRGB `30..243`, bare metal reflectance stays `>= sRGB 180`, metallic masks are binary (`0` or `1`), and roughness standard deviation exceeds `0.02` so zero surfaces look flat or plastic.

### 2.1 Six Shared Tileable PBR Materials (`1024x1024`, `4.0m x 4.0m` = `256 px/m`)

| Material ID | Primary Base (sRGB Hex) | Secondary Mottling / Wear Hexes | Metallic | Roughness Range | Procedural Pattern and Bump Distance | Primary Assignment |
| --- | --- | --- | --- | --- | --- | --- |
| `MAT_TeakDeck_Planks` | `#B57242` (warm amber teak) | `#9A5A32` (dark planks), `#C98A56` (sun-bleached grain), `#4A3326` (caulk seams) | `0.0` | `0.62..0.84` | `16` planks/4m (`0.25m` wide), `2.0m` staggered joints, stretched Noise (`1:8` along U, Detail `4`); Bump `0.004m`, Str `0.65` | Main Deck, Spawn decks, Level 2 walkways, Terraces, Loungers |
| `MAT_Stucco_Cream` | `#E2CFAF` (sun-baked cream plaster) | `#D1B68F` (warm ochre blotches), `#B89872` (base damp wear) | `0.0` | `0.78..0.94` | Dual-octave seamless Noise (`Scale 4, Detail 4` trowel + `Scale 32, Detail 3` sand grit); Bump `0.003m`, Str `0.45` | Hull upper belt, Bridge walls, Wheelhouse, Mast, Railings, Hatch coaming, Backdrop houses |
| `MAT_Stucco_DustyTeal` | `#4E8A87` (weathered coastal teal) | `#3B6D6D` (shaded patina), `#73A49C` (chalky fade), `#C9B290` (5% chipped edges) | `0.0` | `0.66..0.88` | Stucco base + horizontal brush Noise (`Scale 18, Detail 4`); Bump `0.0025m`, Str `0.40` | Level 2 top rails, Bridge waist band, Hatch cap, Aft cabin band, Engine Room stripe |
| `MAT_Terracotta_Plaster` | `#C6623B` (weathered terracotta) | `#A34A2B` (deep clay shadow), `#DA8254` (sun-baked facet), `#D9B78E` (rim dust) | `0.0` | `0.72..0.92` | Broad Noise (`Scale 6, Detail 4`) + Voronoi F1 mineral speckle (`Scale 40`); Bump `0.003m`, Str `0.50` | Bridge roof cap, Planters, Lifeboat body, Hull waterline stripe, Canyon cliffs, Backdrop houses |
| `MAT_Timber_Weathered` | `#8D5029` (aged structural timber) | `#68381C` (deep grain crevices), `#C07D44` (dry ochre edge wear) | `0.0` | `0.65..0.88` | Stretched Wave + Noise grain (`Scale 10, Dist 3.5, Detail 4`); Bump `0.004m`, Str `0.60` | Bar Kiosk posts and counter, Aft pergola beams, Bar stools, Stair treads |
| `MAT_Metal_Industrial` | `#434D56` (charcoal-slate marine steel) | `#5B656E` (dusty coat), `#7B5038` (crevice rust, Met `0`), `#BDC2C7` (bare steel wear, Met `1`) | `0.0` coat / `1.0` edges | `0.38..0.78` | Planar panel seams + low-frequency Noise (`Scale 8, Detail 3`), thresholded edge mask; Bump `0.002m`, Str `0.35` | Engine Room bulkheads, Diesel engine housings, Ladders, Deck cover chests, Davit mounts |

### 2.2 Shared Hero Trim and Motif Atlas (`MAT_TrimAtlas_Barco`, `2048x2048` = `512 px/m`)
Reserve an `8 px` (`0.0039` UV) gutter around every cell to prevent mipmap bleed.

| Atlas Cell | UV Bounds `[u0..u1, v0..v1]` | Pixel Size | Exact Palette (sRGB Hex) and PBR Properties | Assignment |
| --- | --- | --- | --- | --- |
| `1A` Red/Cream Awning | `[0.00..0.50, 0.75..1.00]` | `1024x512` | Alternating `#B84B32` (faded terracotta-red) and `#E6D3B3` (cream), `8` stripes, woven canvas Noise, Met `0`, Rough `0.84..0.94`, Bump `0.0015m` | Aft Balcony pergola canopy, Walkway canopies, Shared Map 1/2/4 stalls |
| `1B` Tri-Color Bar Canopy | `[0.50..1.00, 0.75..1.00]` | `1024x512` | Alternating `#B84B32`, `#E6D3B3`, `#4E8A87` stripes + valance border `[V: 0.75..0.79]`, Met `0`, Rough `0.84..0.94`, Bump `0.0015m` | Central Bar Kiosk hipped roof canopy |
| `2A` Geometric Triangle Band | `[0.00..1.00, 0.625..0.75]` | `2048x256` | Tileable horizontal sawtooth triangles (`#C6623B`, `#4E8A87`, `#E2CFAF`) on matte stucco, Met `0`, Rough `0.78..0.92`, Bump `0.0025m` | Bar Kiosk counter skirt, Level 2 railing inner faces, Hatch coaming skirt |
| `2B` Zigzag Chevron Band | `[0.00..1.00, 0.50..0.625]` | `2048x256` | Tileable warm cream (`#DEC5A0`) zigzag chevron over terracotta (`#C6623B`) clay, Met `0`, Rough `0.72..0.90`, Bump `0.003m` | Terracotta agave planters, Suspended lifeboat hull bands |
| `3A` Bridge Sunburst Relief | `[0.00..0.25, 0.25..0.50]` | `512x512` | Semicircular 9-ray terracotta-gold sunburst (`#D98245` / `#C6623B`) recessed in `#E2CFAF` cream arch, Met `0`, Rough `0.76..0.90`, Bump `0.005m` | Bow Bridge West overhanging brow focal emblem |
| `3B` Life Ring + Glass + Lamp | `[0.25..0.50, 0.25..0.50]` | `512x512` | `[0.25..0.50, 0.375..0.50]`: Life ring (`#E4D8C3` and `#C24830`, Met `0`, Rough `0.70`). `[0.375..0.50, 0.25..0.375]`: Tinted Bridge glass (`#273847`, Met `0`, Rough `0.14`). `[0.25..0.375, 0.25..0.375]`: Amber lamp (`#F2B857`, Emissive Str `2.5`) | Life rings, Wheelhouse windows, Engine Room and Hatch bulkhead lights |
| `3C` Copper Pipes + Caution | `[0.50..1.00, 0.25..0.50]` | `1024x512` | Tarnished copper (`#C47E52` Met `1`, `#4F7B6F` verdigris Met `0`, Rough `0.35..0.68`) + diagonal marine hazard stripe (`#C98A36` / `#3E464D`) | Engine manifolds, Overhead pipes, Ladder hatch collars, Bulkhead pinch frames |
| `4A` Crate & Barrel Stave Wood | `[0.00..0.50, 0.00..0.25]` | `1024x512` | Warm honey-amber planks matching `prop03` (`#C27636` base, `#985424` grooves, `#D69856` dry worn edges), Met `0`, Rough `0.64..0.86`, Bump `0.0035m` | Cargo crates, Mezcal barrel staves, Crate stacks |
| `4B` Forged Iron Hoops | `[0.50..0.75, 0.00..0.25]` | `512x512` | Dark oxidized iron (`#4D4642` Met `0`) + worn bare rim (`#B8BCC0` Met `1`), Rough `0.45..0.74`, Bump `0.002m` | Mezcal barrel iron bands, Crate corner straps, Davit rigging blocks |
| `4C` Agave & Coastal Foliage | `[0.75..1.00, 0.00..0.25]` | `512x512` | Smooth leaf gradient (`#526E55` root -> `#738D66` mid -> `#B8B472` sun tip), Met `0`, Rough `0.58..0.74`, subtle vein Bump `0.0015m` | Agave planter blades, Backdrop coastal trees and canyon shrubs |

### 2.3 Exact Cycles Baking Settings (`wp0_materials.py`)
- **Bake Geometry:** Planar `4.0m x 4.0m` single-quad mesh with exact `[0,1]x[0,1]` UVs. All tileable shader trees use 4D seamless periodic Noise mapping (`cos/sin` torus projection) for zero border seams.
- **Render Engine:** `CYCLES`, device `METAL` (macOS Apple Silicon GPU, automatic fallback to `CPU`), `samples = 64`, `use_denoising = False` on data passes (prevents normal and roughness blur), `bake.margin = 16` (`EXTEND`) on the trim atlas and `0` on seamless tileables.
- **Channel Bake Sequence:**
  1. `Albedo`: route Principled Base Color into `ShaderNodeEmission(Strength=1.0)`, bake `EMIT`, save 8-bit RGB PNG (`sRGB`, alpha `1.0`).
  2. `Roughness` and `Metallic`: route each into `ShaderNodeEmission(Strength=1.0)`, bake `EMIT` into `32-bit float` `Non-Color` buffers. Threshold `Metallic` post-bake (`>= 0.5 -> 1.0`, else `0.0`) to remove fractional gray borders. Pack `(Metallic, Metallic, Metallic, 1.0 - Roughness)` into 8-bit RGBA `<mat>_MetallicSmoothness.png` using raw linear PNG write.
  3. `Normal`: native Cycles `NORMAL` bake, `normal_space = 'TANGENT'`, `normal_r = 'POS_X'`, `normal_g = 'POS_Y'`, `normal_b = 'POS_Z'`, `Non-Color`, 8-bit RGB PNG.
  4. `AO`: bake height and cavity AO mask via `EMIT` (tileables) or Cycles `AO` (`distance = 0.5m`, 64 samples, trim atlas), `Non-Color`, 8-bit Grayscale PNG.
  5. `Emission` (trim atlas only): bake `EMIT`, `sRGB`, 8-bit RGB PNG.
- **Mandatory Verification:** Reconstruct all 7 materials in `materials.blend` from the baked PNGs via `bx_materials.pbr_from_textures()`, then run `bx_materials.audit_material()` (`0` errors) and `bx_materials.value_report()` (`0` problems).

---

## 3. Complete Reusable Asset Catalog (`WP0` to `WP6`)

### `WP0`: Shared Material Library and Trim Sheet Baker
- **Deliverables:** `assets-src/heavy-masters/el_barco_dorado/materials.blend`, 29 baked PNGs in `game/Assets/Art/Maps/ElBarcoDorado/Textures/`, and `artifacts/el_barco_dorado/renders/gate_00_materials.png`.

### `WP1`: Playable Props and Shared Cover Kit (11 Assets; First 5 = Gate 1 Pilot)

| `asset_id` | Dimensions `W x D x H` (m) | Pivot | LOD0 Tris | Materials | Symmetry / Cross-Map Reuse | Collider Shape | Output Filename |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `prop_bar_kiosk` *(Pilot)* | `7.00 x 3.00 x 3.20` (counter `1.10`, eave `2.35`) | Bottom-center `(0,0,0)` | `1,650` | `MAT_Timber_Weathered`, `MAT_Stucco_Cream`, `MAT_TrimAtlas_Barco` | X/Y symmetrical posts; canopy script reused for Map 1/2/4 stalls | `UBX_00` counter (`6.4x2.2x1.1`), `UBX_01` roof (`7.0x3.0x0.85`) | `Meshes/Props/prop_bar_kiosk.fbx` |
| `prop_crate_large` *(Pilot)* | `1.20 x 1.20 x 1.10` | Bottom-center `(0,0,0)` | `260` | `MAT_TrimAtlas_Barco` | 4-way symmetric; **REUSE: Barrio Doble, Mirador Mezcal, Mercado Puerto** | `UBX_prop_crate_large_00` (`1.2x1.2x1.1`) | `Meshes/Props/prop_crate_large.fbx` |
| `prop_crate_small` *(Pilot)* | `0.80 x 0.80 x 0.70` | Bottom-center `(0,0,0)` | `220` | `MAT_TrimAtlas_Barco` | 4-way symmetric; **REUSE: Barrio Doble, Mirador Mezcal, Mercado Puerto** | `UBX_prop_crate_small_00` (`0.8x0.8x0.7`) | `Meshes/Props/prop_crate_small.fbx` |
| `prop_mezcal_barrel` *(Pilot)* | `0.72 x 0.72 x 1.05` | Bottom-center `(0,0,0)` | `380` | `MAT_TrimAtlas_Barco` | 12-fold radial; **REUSE: Barrio Doble, Mirador Mezcal, Mercado Puerto** | `UCX_prop_mezcal_barrel_00` (12-sided prism, 24 verts) | `Meshes/Props/prop_mezcal_barrel.fbx` |
| `prop_agave_planter` *(Pilot)* | `1.00 x 1.00 x 1.40` (pot `0.80`) | Bottom-center `(0,0,0)` | `440` | `MAT_TrimAtlas_Barco`, `MAT_Terracotta_Plaster` | 10-sided pot; **REUSE: Barrio Doble, Mirador Mezcal, Mercado Puerto** | `UCX_prop_agave_planter_00` (pot only `0.85m` tall, 20 verts) | `Meshes/Props/prop_agave_planter.fbx` |
| `prop_crate_pallet_stack` | `2.40 x 1.40 x 1.40` | Bottom-center `(0,0,0)` | `480` | `MAT_TrimAtlas_Barco` | Head-glitch `1.40m` block; **REUSE: Barrio Doble, Mirador Mezcal, Mercado Puerto** | `UBX_prop_crate_pallet_stack_00` (`2.4x1.4x1.4`) | `Meshes/Props/prop_crate_pallet_stack.fbx` |
| `prop_davit_lifeboat` | `5.00 x 1.80 x 2.60` | Rail mount base center `(0,0,0)` | `1,450` | `MAT_Stucco_Cream`, `MAT_Terracotta_Plaster`, `MAT_TrimAtlas_Barco`, `MAT_Metal_Industrial` | X-symmetric; mirrored North and South via `rot_z = 0 / 180` | `UCX_00` hull (32 verts) + `UBX_01/02` davit posts | `Meshes/Props/prop_davit_lifeboat.fbx` |
| `prop_bar_stool` | `0.42 x 0.42 x 0.72` | Bottom-center `(0,0,0)` | `180` | `MAT_Timber_Weathered` | 4-way symmetric; **REUSE: Barrio Doble, Mercado Puerto** | `UBX_prop_bar_stool_00` (`0.42x0.42x0.72`) | `Meshes/Props/prop_bar_stool.fbx` |
| `prop_deck_lounger` | `0.75 x 2.00 x 0.80` | Bottom-center `(0,0,0)` | `320` | `MAT_Timber_Weathered`, `MAT_TeakDeck_Planks` | X-symmetric; Map 3 Bow Terrace | `UBX_prop_deck_lounger_00` (`0.75x2.0x0.55`) | `Meshes/Props/prop_deck_lounger.fbx` |
| `prop_life_ring` | `0.70 x 0.14 x 0.70` | Back-mount center `(0,0,0)` | `240` | `MAT_TrimAtlas_Barco` | Radial; **REUSE: Mercado Puerto harbor walls** | `None` (wall dressing) | `Meshes/Props/prop_life_ring.fbx` |
| `prop_deck_cover_chest` | `2.00 x 1.00 x 1.10` | Bottom-center `(0,0,0)` | `340` | `MAT_Metal_Industrial`, `MAT_Stucco_DustyTeal` | X/Y symmetric waist cover; **REUSE: Mirador Mezcal, Mercado Puerto** | `UBX_prop_deck_cover_chest_00` (`2.0x1.0x1.1`) | `Meshes/Props/prop_deck_cover_chest.fbx` |

### `WP2`: Yacht Hull, Main Deck, Level 2 Walkways, Railings, Stairs, and Hatch Cutout (11 Assets)

| `asset_id` | Dimensions `W x D x H` (m) | Pivot | LOD0 Tris | Materials | Symmetry / Reuse Notes | Collider Shape | Output Filename |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `arch_hull_midship` | `28.00 x 20.00 x 5.00` (`Z: -5.0..0.0`) | Ship origin `(0,0,0)` | `2,400` | `MAT_TeakDeck_Planks`, `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_Terracotta_Plaster` | Built with Y-mirror; collapsed before `6.0x2.5m` hatch cutout at `(0,-3.75)` | `UBX_00..03` deck slabs around hatch + `UBX_04/05` hull walls | `Meshes/Architecture/arch_hull_midship.fbx` |
| `arch_hull_stern` | `12.00 x 20.00 x 6.15` (`Z: -5.0..+1.15`) | East seam center `(0,0,0)` | `1,600` | `MAT_TeakDeck_Planks`, `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_Terracotta_Plaster` | Y-symmetric; tapers to `16.0m` transom; `1.2x1.2m` ladder hatch at `X=-7.5` local | `UBX_00..03` deck slabs around shaft + `UCX_04` transom bulwark | `Meshes/Architecture/arch_hull_stern.fbx` |
| `arch_hull_bow` | `12.00 x 20.00 x 6.15` (`Z: -5.0..+1.15`) | West seam center `(0,0,0)` | `1,850` | `MAT_TeakDeck_Planks`, `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_Terracotta_Plaster` | Y-symmetric; tapers to cruiser bow tip; `1.2x1.2m` ladder hatch at `X=+7.5` local | `UBX_00..03` deck slabs around shaft + `UCX_04` bow bulwark | `Meshes/Architecture/arch_hull_bow.fbx` |
| `arch_walkway_lvl2_4m` | `4.00 x 2.50 x 4.05` (deck at `Z=+3.0`, outer rail `+4.05`) | Inner-west floor corner `(0,0,0)` | `460` | `MAT_TeakDeck_Planks`, `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_Terracotta_Plaster` | `14` instances (`7` North `rot=0`, `7` South `rot=180`); `Z=+2.7m` soffit | `UBX_00` slab (`4.0x2.5x0.3`) + `UBX_01` outer gunwale (`4.0x0.5x1.05`) | `Meshes/Architecture/arch_walkway_lvl2_4m.fbx` |
| `arch_railing_teal_4m` | `4.00 x 0.25 x 1.05` | Bottom-west center `(0,0,0)` | `220` | `MAT_Stucco_DustyTeal`, `MAT_Stucco_Cream`, `MAT_TrimAtlas_Barco` | `14` instances; **REUSE: Barrio Doble, Mercado Puerto balconies** | `UBX_arch_railing_teal_4m_00` (`4.0x0.25x1.05`) | `Meshes/Architecture/arch_railing_teal_4m.fbx` |
| `arch_railing_open_4m` | `4.00 x 0.15 x 1.05` | Bottom-west center `(0,0,0)` | `280` | `MAT_Stucco_Cream`, `MAT_Metal_Industrial` | `10` instances on terraces and lifeboat rail notches | `UBX_arch_railing_open_4m_00` (player-only rail layer) | `Meshes/Architecture/arch_railing_open_4m.fbx` |
| `arch_stair_exterior` | `4.50 x 2.40 x 3.00` (`15` steps `0.20x0.30m`) | Bottom-front center `(0,0,0)` | `680` | `MAT_Timber_Weathered`, `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal` | `4` instances (Aft/Bow x North/South); **REUSE: Map 1/4 exterior stairs** | `UCX_arch_stair_exterior_RAMP` (6-vert wedge) + `UBX_01/02` curbs | `Meshes/Architecture/arch_stair_exterior.fbx` |
| `arch_hatch_coaming` | `6.00 x 2.50 x 4.00` (`Z: -3.0..+1.0`) | Deck-level center `(0,0,0)` | `1,250` | `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_Timber_Weathered`, `MAT_Metal_Industrial`, `MAT_TrimAtlas_Barco` | `15` steps descending East (`0.20x0.28m`) + center handrail + East lamp | `UBX_00..02` coaming walls (`0.95m`) + `UCX_arch_hatch_coaming_RAMP` | `Meshes/Architecture/arch_hatch_coaming.fbx` |
| `arch_terrace_underpass_bay` | `5.00 x 15.00 x 3.00` | Floor center `(0,0,0)` | `960` | `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_TeakDeck_Planks`, `MAT_Terracotta_Plaster` | Y-symmetric twin `2.2x2.4m` pass-through arches; `2` instances (Aft and Bow) | `UBX_00..02` bulkhead piers + `UBX_03` terrace floor slab (`Z=2.7..3.0`) | `Meshes/Architecture/arch_terrace_underpass_bay.fbx` |
| `arch_planter_pedestal` | `1.20 x 1.20 x 0.45` | Bottom-center `(0,0,0)` | `120` | `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal` | `4` instances atop exterior stair landings (`y = ±4.4m`, flush beside stair curb) | `UBX_arch_planter_pedestal_00` (`1.2x1.2x0.45`) | `Meshes/Architecture/arch_planter_pedestal.fbx` |
| `arch_water_plane` | `900.00 x 900.00 x 0.00` | Center `(0,0,0)` | `512` | Unity URP stylized coastal water shader (`#1D6B82`) | Concentric subdivided plane at `Z = -1.80m` | `None` (kill trigger in Unity below `Z=-1.5m`) | `Meshes/Architecture/arch_water_plane.fbx` |

### `WP3`: Bow Bridge Superstructure and Aft Balcony Canopy (4 Assets)

| `asset_id` | Dimensions `W x D x H` (m) | Pivot | LOD0 Tris | Materials | Symmetry / Reuse Notes | Collider Shape | Output Filename |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `hero_bow_bridge_cabin` | `5.00 x 12.00 x 3.30` (on `Z=+3.0` -> `+6.3`) | Bottom-center `(0,0,0)` | `2,850` | `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_Terracotta_Plaster`, `MAT_TrimAtlas_Barco`, `MAT_TeakDeck_Planks` | Playable cabin (`3.6x8.0m`), sunburst relief on West brow, West and North doors, firing windows (`1.1m` sill) | `UBX_00..05` perimeter walls (open doors and windows) + `UBX_06` roof | `Meshes/Architecture/hero_bow_bridge_cabin.fbx` |
| `hero_bow_wheelhouse_mast` | `5.20 x 7.40 x 4.50` (`Z: +6.0..+10.5`) | Bottom-center `(0,0,0)` | `1,550` | `MAT_Stucco_Cream`, `MAT_Terracotta_Plaster`, `MAT_TrimAtlas_Barco`, `MAT_Metal_Industrial` | 16-segment curved observation windows, saucer visor, tapered mast, twin yardarms, 12x8 radome | `UCX_hero_bow_wheelhouse_mast_00` (simplified cylinder, 32 verts) | `Meshes/Architecture/hero_bow_wheelhouse_mast.fbx` |
| `hero_aft_balcony_canopy` | `5.00 x 15.00 x 3.20` (on `Z=+3.0` -> `+6.2`) | Bottom-center `(0,0,0)` | `1,680` | `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_Terracotta_Plaster`, `MAT_Timber_Weathered`, `MAT_TrimAtlas_Barco` | Y-symmetric Aft bulkhead + timber pergola + Band 1 red/cream striped awning | `UBX_00..05` timber posts and bulkhead walls (`2.5m` clear headroom) | `Meshes/Architecture/hero_aft_balcony_canopy.fbx` |
| `arch_walkway_canopy_4m` | `4.00 x 2.50 x 2.90` | Inner-west floor corner `(0,0,0)` | `340` | `MAT_Timber_Weathered`, `MAT_TrimAtlas_Barco` | `4` instances (`2` North-West, `2` South-West); **REUSE: Map 1/4 street awnings** | `UBX_00/01` timber posts (`0.22x0.22x2.8m`) | `Meshes/Architecture/arch_walkway_canopy_4m.fbx` |

### `WP4`: Below-Deck Engine Room Corridor (6 Assets)

| `asset_id` | Dimensions `W x D x H` (m) | Pivot | LOD0 Tris | Materials | Symmetry / Reuse Notes | Collider Shape | Output Filename |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sub_engine_room_shell` | `16.00 x 5.20 x 2.70` (`Z: -3.0..-0.3`) | Floor center `(0,0,0)` | `1,420` | `MAT_Metal_Industrial`, `MAT_Stucco_DustyTeal`, `MAT_Stucco_Cream` | Structural hull ribs every `2.0m`; East/West `3.0m` portals; South `2.0m` hatch portal at `X=+1..+3` | `UBX_00..05` floor, ceiling, 4 walls (portals open) | `Meshes/EngineRoom/sub_engine_room_shell.fbx` |
| `sub_tunnel_segment_4m` | `4.00 x 3.00 x 2.70` | Floor west-center `(0,0,0)` | `380` | `MAT_Metal_Industrial`, `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_TrimAtlas_Barco` | `6` instances (`3` West, `3` East) with warm ceiling light strips | `UBX_00..03` floor, ceiling, left and right walls | `Meshes/EngineRoom/sub_tunnel_segment_4m.fbx` |
| `sub_bulkhead_pinch` | `1.00 x 3.00 x 2.70` | Bottom-center `(0,0,0)` | `260` | `MAT_Metal_Industrial`, `MAT_TrimAtlas_Barco` | `2` instances (`X = ±10.0m`); `1.8m x 2.3m` clear beveled choke doorway | `UBX_00/01` left and right bulkhead jambs | `Meshes/EngineRoom/sub_bulkhead_pinch.fbx` |
| `sub_ladder_shaft` | `2.50 x 3.00 x 3.15` (`Z: -3.0..+0.15`) | Bottom-center `(0,0,0)` | `640` | `MAT_Metal_Industrial`, `MAT_Stucco_DustyTeal`, `MAT_TrimAtlas_Barco` | `2` instances (Stern `rot=0`, Bow `rot=180`); `10` rungs, `1.2x1.2m` top hatch | `UBX_00..03` walls + `UBX_LADDER_TRIGGER` (`0.65x0.35x3.1`) | `Meshes/EngineRoom/sub_ladder_shaft.fbx` |
| `sub_engine_generator` | `4.00 x 1.40 x 1.50` | Bottom-center `(0,0,0)` | `1,150` | `MAT_Metal_Industrial`, `MAT_TrimAtlas_Barco` | `2` instances; `1.50m` cover; **REUSE: Mirador Mezcal distillery machinery** | `UBX_sub_engine_generator_00` (`4.0x1.4x1.5`) | `Meshes/EngineRoom/sub_engine_generator.fbx` |
| `sub_overhead_pipe_4m` | `4.00 x 0.80 x 0.35` | Top-west center `(0,0,0)` | `220` | `MAT_TrimAtlas_Barco`, `MAT_Metal_Industrial` | `8` instances mounted at `Z = -0.65m` (`2.35m` headroom below) | `None` (above player height) | `Meshes/EngineRoom/sub_overhead_pipe_4m.fbx` |

### `WP5`: Distant Coastal Cove Backdrop (Non-Playable Sky-Ring `60m` to `350m`, 5 Assets)

| `asset_id` | Dimensions `W x D x H` (m) | Pivot | LOD0 Tris | Materials | Symmetry / Reuse Notes | Collider Shape | Output Filename |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bg_canyon_cliff_wall` | `120.0 x 60.0 x 75.0` | Sea-level center `(0,0,0)` | `1,400` | `MAT_Terracotta_Plaster`, `MAT_Stucco_Cream` | `3` rotated and scaled instances wrapping NW, N, NE cove (`90m..220m` out) | `None` | `Meshes/Backdrop/bg_canyon_cliff_wall.fbx` |
| `bg_favela_cluster_a` | `40.0 x 28.0 x 24.0` | Bottom-center `(0,0,0)` | `1,850` | `MAT_Terracotta_Plaster`, `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_TrimAtlas_Barco` | `2` instances (`18` stacked hillside houses + stone cove stair, zero interior faces) | `None` | `Meshes/Backdrop/bg_favela_cluster_a.fbx` |
| `bg_favela_cluster_b` | `26.0 x 18.0 x 14.0` | Bottom-center `(0,0,0)` | `950` | `MAT_Terracotta_Plaster`, `MAT_Stucco_Cream`, `MAT_Stucco_DustyTeal`, `MAT_TrimAtlas_Barco` | `2` instances (`9` coastal cliffside hamlet houses) | `None` | `Meshes/Backdrop/bg_favela_cluster_b.fbx` |
| `bg_aqueduct_bridge` | `85.0 x 5.0 x 32.0` | Bottom-center `(0,0,0)` | `920` | `MAT_Stucco_Cream`, `MAT_Terracotta_Plaster` | `1` hero landmark (`6` stone arches spanning East canyon at `~200m` distance) | `None` | `Meshes/Backdrop/bg_aqueduct_bridge.fbx` |
| `bg_coastal_tree_clump` | `6.0 x 6.0 x 8.0` | Bottom-center `(0,0,0)` | `180` | `MAT_TrimAtlas_Barco`, `MAT_Timber_Weathered` | `10` instances; angular solid foliage crowns (zero alpha overdraw) | `None` | `Meshes/Backdrop/bg_coastal_tree_clump.fbx` |

### `WP6`: Scene Assembler and Budget Totals
- **Script:** `tools/blender/el_barco_dorado/wp6_assemble_and_render.py`
- **Scene Budget Totals (All `159` Instances Combined):**
  - `WP1` Props (60 instances): `23,070` tris.
  - `WP2` Hull, Walkways, Railings, Stairs, Hatch (53 instances): `25,052` tris.
  - `WP3` Bridge, Wheelhouse and Mast, Aft and Walkway Canopies (7 instances): `7,440` tris.
  - `WP4` Engine Room, Tunnels, Bulkheads, Ladders, Engines, Pipes (21 instances): `9,560` tris.
  - `WP5` Distant Cove Backdrop (18 instances): `12,520` tris.
  - **Grand Total Static Map (LOD0):** **`77,642` triangles**, **7 baked PBR materials** (+ 1 water + 1 sky = **9 materials total**), estimated **40 to 65 SRP batched draw calls** (under the `180` draw-call scene budget).

---

## 4. Exact Placement Manifest

The machine-readable coordinates for all **12 spawn points** and **159 placed instances** live in [`tools/blender/el_barco_dorado/placement.json`](../../tools/blender/el_barco_dorado/placement.json), aligned to `plan03` columns `A..J` (`5.2m` each across `X: -26.0..+26.0`). Both `wp6_assemble_and_render.py` (Blender) and the future Unity scene builder read the same file.

---

## 5. Locked Visual References

| Reference | Scope | Asset |
| --- | --- | --- |
| Primary Vista | Eastward Main Deck, Level 2 walkways, lifeboat davit, coastal backdrop | [`map03_el_barco_dorado_hijacked.png`](../../assets-src/concept-art/maps/map03_el_barco_dorado_hijacked.png) |
| Tactical Radar Plan | Exact 3-lane layout, stairs, hatch, below-deck engine room corridor | [`plan03_el_barco_dorado_hijacked.png`](../../assets-src/concept-art/maps/plan03_el_barco_dorado_hijacked.png) |
| Shared Cover Kit | Mezcal barrel, wooden crates, terracotta agave planter | [`prop03_mezcal_barrel_cover.png`](../../assets-src/concept-art/props/prop03_mezcal_barrel_cover.png) |
| Hero Ref 01 | Isolated Bow Bridge cabin, sunburst relief, wheelhouse, radar mast | [`ref01_bow_bridge_isolated.png`](../../assets-src/concept-art/maps/el_barco_dorado/ref01_bow_bridge_isolated.png) |
| Hero Ref 02 | Reverse Westward vista from Bow Terrace toward Aft Balcony pergola | [`ref02_aft_balcony_reverse_vista.png`](../../assets-src/concept-art/maps/el_barco_dorado/ref02_aft_balcony_reverse_vista.png) |
| Hero Ref 03 | Below-Deck Engine Room corridor, twin generators, copper pipes, hatch shaft | [`ref03_engine_room_interior.png`](../../assets-src/concept-art/maps/el_barco_dorado/ref03_engine_room_interior.png) |
| Hero Ref 04 | Isolated Gate 1 Pilot Bar Kiosk pavilion and bar stools | [`ref04_bar_kiosk_isolated.png`](../../assets-src/concept-art/maps/el_barco_dorado/ref04_bar_kiosk_isolated.png) |

---

## 6. Progressive Visual Gate and Budget Control Protocol

**Hard Iteration Cap:** Maximum **2 fix iterations** per asset or gate. If an audit or visual check still fails after fix iteration 2, stop that work package, write the failing metric JSON and render path to `artifacts/el_barco_dorado/BLOCKED.md`, and wait for owner review.

### Gate 0: Material Swatches and Trim Atlas (`WP0`)
- **Outputs:** `artifacts/el_barco_dorado/renders/gate_00_materials.png` (`bx_materials.preview()` contact sheet for all 7 materials in `studio` and `roughness` rigs across `BLENDER_EEVEE` and `CYCLES`), `gate_00_trim_atlas_unlit.png`, and `gate_00_tiling_check.png`.
- **Pass Thresholds:** `bx_materials.audit_material()` = `0` errors on all 7 baked materials; `bx_materials.value_report()` = `0` problems (`roughness_std >= 0.02`, `metallic_grey_fraction <= 0.01`); zero tile seams; EEVEE matches Cycles.

### Gate 1: Pilot Prop Pack (`WP1` Pilot: 5 Assets)
- **Scope:** `prop_bar_kiosk`, `prop_crate_large`, `prop_crate_small`, `prop_mezcal_barrel`, `prop_agave_planter`.
- **Outputs:** `artifacts/el_barco_dorado/renders/gate_01_pilot_review.png` (`bx_review.review()` contact sheet: `front, threequarter, top, low` x `matcap, wire, silhouette`, with back-face culling ON) and `gate_01_pilot_lit.png` (all 5 props staged on `MAT_TeakDeck_Planks` beside a `1.8m` scale mannequin under the 4:1 golden sun rig).
- **Pass Thresholds:** `bx_audit.deliverable(profile="game", ground=0.0)` passes with `0` errors; `HS.shading_audit()` reports `0` non-manifold edges, `smear_worst_deg <= 3.0`, `clamp_ratio < 0.1`; `bxe.round_trip()` returns `0` diffs; LOD0 triangle budgets met.
- **Sign-Off:** Pause for owner approval before starting `WP2` and parallel packages.

### Gate 2: Full Yacht Hull and Main Deck Sightlines (`WP2` + `WP1` Assembled)
- **Outputs (5 Fixed Verification Cameras in Blender Z-Up Meters):**
  1. `gate_02_cam01_map03_match.png`: Pos `(-14.5, +8.0, +4.65)` -> Target `(+18.0, -1.5, +3.5)`, `95` deg FOV (`1536x1024`).
  2. `gate_02_cam02_plan03_ortho.png`: Pos `(0.0, 0.0, +45.0)` -> `-Z`, Ortho Scale `56.0m` (`1024x1024`).
  3. `gate_02_cam03_spawn_a.png`: Pos `(-23.0, 0.0, +1.65)` -> `(+1, 0, 0)`, `95` deg FOV.
  4. `gate_02_cam04_spawn_b.png`: Pos `(+22.5, 0.0, +1.65)` -> `(-1, 0, 0)`, `95` deg FOV.
  5. `gate_02_cam05_traversal.png`: Pos `(-5.0, -4.0, +1.65)` -> `(+10.0, -3.5, +1.5)`, `90` deg FOV with `1.8m` scale capsules on stairs, hatch, and cover.
- **Pass Thresholds:** `bx_audit.deliverable()` passes on all `WP2` meshes; zero seam gaps or z-fighting across `4m` joints; `verify_metrics.py` passes `100%` (stair slope `<= 36` deg, headroom `>= 2.35m`, doorway width `>= 1.8m`, waist cover `1.05..1.15m`, `0` direct spawn-to-spawn LOS rays).

### Gate 3: Parallel Final Build and Full Scene Assembly (`WP3`, `WP4`, `WP5` -> `WP6`)
- **Parallel Rule:** Run `wp3_superstructure.py`, `wp4_engine_room.py`, and `wp5_backdrop.py` concurrently in 3 separate headless Blender processes (disjoint output folders, 1 Blender process per subagent), then run `wp6_assemble_and_render.py`.
- **Lighting Rig (`wp6`):**
  - Sun Key: Azimuth `220` deg (SW -> NE diagonal shadows across ~40% of Main Deck), Elevation `22` deg, Color `#FFD49B`, Strength `5.0`, Angle `1.5` deg.
  - Sky Fill: Gradient World (`Zenith #3B557A`, `Horizon #E6A96E`, `Nadir #283A56`), Strength `1.25` (4:1 contrast, cool indigo-slate shadows).
  - Depth Haze: mist ramp from `65m` to `340m`, tint `#E8B87E`, density `0.0028`.
  - Engine Room Lamps: 5 warm amber lights (`#FFB85C`, `120W`) inside Engine Room and Hatch East lip.
- **Outputs (8 Fixed Verification Cameras):**
  1. `gate_03_cam01_map03_hero.png`: Exact `map03` rematch (`-14.5, +8.0, +4.65` -> `+18.0, -1.5, +3.5`, `95` deg FOV, `1536x1024`).
  2. `gate_03_cam02_reverse_aft.png`: Bow Terrace (`+14.5, -2.5, +4.65` -> `-16.5, +1.0, +2.0`, `95` deg FOV, `1536x1024`).
  3. `gate_03_cam03_aerial_3quarter.png`: High overview (`-34.0, -28.0, +24.0` -> `0.0, 0.0, +2.0`, `75` deg FOV, `1536x1024`).
  4. `gate_03_cam04_plan_topdown.png`: Top-down orthographic (`0.0, 0.0, +45.0`, Ortho Scale `56.0m`, `1024x1024`).
  5. `gate_03_cam05_engine_room.png`: Engine Room (`-8.5, -1.2, -1.35` -> `+6.0, 0.0, -1.5`, `95` deg FOV, `1536x1024`).
  6. `gate_03_cam06_below_cutaway.png`: Below-deck orthographic slice (`0.0, 0.0, -0.4`, deck hidden, Ortho Scale `52.0m`, `1024x1024`).
  7. `gate_03_cam07_bridge_window.png`: Bridge interior (`+18.5, +1.5, +4.65` -> `-10.0, 0.0, +1.0`, `95` deg FOV, `1536x1024`).
  8. `gate_03_cam08_north_flank.png`: North Deck Level 2 (`-10.0, +8.5, +4.65` -> `+16.0, +8.5, +4.0`, `95` deg FOV, `1536x1024`).
- **Pass Thresholds (`renders/scene_budget_report.json`):** `100%` of 37 assets pass `bx_audit.deliverable(profile="game")` and `bxe.round_trip()`; total LOD0 triangles `<= 85,000`; unique materials `<= 9`; combined `.fbx` + `.png` size `<= 40 MiB`; `./scripts/asset-hygiene` exits `0`.

---

## 7. Repository Directory Layout and LFS / Manifest Rules

```text
tools/blender/el_barco_dorado/             # Plain-text Python & JSON (zero Git LFS cost)
  config.py                                # Metric constants, palette hexes, UV rects, bake params
  placement.json                           # Authoritative 159-instance coordinate & spawn manifest
  run_all.sh                               # macOS orchestrator (--gate 0|1|2|3, parallel WP3-5)
  verify_metrics.py                        # Automated stair/headroom/cover/spawn-LOS checks
  lib/
    mesh_utils.py                          # Grid builders, bevel/WN stacks, collider generators
    uv_utils.py                            # 256/512 px/m UV projection + UVMap_Light packing
    export_utils.py                        # bx_audit + bxe.export("unity") + round_trip wrapper
    lighting_rig.py                        # 4:1 golden sun, indigo sky, depth haze setup
  wp0_materials.py                         # Procedural shaders, Cycles bake, bx_materials audit
  wp1_props.py                             # 11 props (--pilot-only flag for Gate 1)
  wp2_hull_decks.py                        # 11 hull, deck, walkway, stair, hatch modules
  wp3_superstructure.py                    # Bow Bridge, Wheelhouse/Mast, Aft & Walkway canopies
  wp4_engine_room.py                       # Engine Room, tunnels, bulkheads, ladders, engines, pipes
  wp5_backdrop.py                          # Canyon cliffs, favela clusters, aqueduct, coastal trees
  wp6_assemble_and_render.py               # Scene assembly, Gate 2/3 renders, scene_budget_report.json

assets-src/
  concept-art/maps/el_barco_dorado/        # 4 hero refs (LFS + assets/manifest.yaml)
  heavy-masters/el_barco_dorado/           # Gitignored (.blend masters, zero LFS cost)

artifacts/el_barco_dorado/                 # Gitignored (local gate renders and JSON reports)

game/Assets/Art/Maps/ElBarcoDorado/        # Unity 6.7 LTS URP runtime assets
  Data/
    el_barco_dorado_placement.json         # Synced copy for Unity code-first scene generator
  Textures/                                # 29 baked PNGs (~15 MiB total, LFS + manifest.yaml)
  Materials/                               # 7 Unity URP/Lit .mat files (Editor-generated YAML)
  Meshes/                                  # 37 binary .fbx files (~12 MiB total, LFS + manifest.yaml)
    Props/
    Architecture/
    EngineRoom/
    Backdrop/
```

### LFS and Manifest Rules
1. Keep `.blend` masters in `assets-src/heavy-masters/el_barco_dorado/` (gitignored) and iterative gate renders in `artifacts/el_barco_dorado/` (gitignored) so total committed LFS growth stays under `~30 MiB`.
2. Register every committed `.fbx` and `.png` in `assets/manifest.yaml` (`tool_or_model: "Blender 5.2 LTS"`, `license: "Original-Author"`, `commercial_use: true`, `eu_valid: true`, `redistributable_public_repo: true`, `approved_by: "Paul"`).
3. Never hand-create Unity `.meta` files; run `./scripts/bootstrap-unity-project` on macOS so Unity generates deterministic `.meta` GUIDs, then verify with `./scripts/asset-hygiene` and `./scripts/lint`.

---

## Sources
- [`docs/design/art-direction.md`](art-direction.md)
- [`docs/design/maps.md`](maps.md)
- [`docs/design/14-maps.md`](14-maps.md)
- [`docs/design/15-performance.md`](15-performance.md)
- [`docs/design/17-content.md`](17-content.md)
- [`.agents/skills/scenario-blender-expert/SKILL.md`](../../.agents/skills/scenario-blender-expert/SKILL.md)
- [`.agents/skills/scenario-blender-hard-surface/SKILL.md`](../../.agents/skills/scenario-blender-hard-surface/SKILL.md)
- [`.agents/skills/scenario-blender-texturing-shading/SKILL.md`](../../.agents/skills/scenario-blender-texturing-shading/SKILL.md)
- [`.agents/skills/scenario-blender-export/SKILL.md`](../../.agents/skills/scenario-blender-export/SKILL.md)
- [`.agents/skills/gamedev-modular-kit/SKILL.md`](../../.agents/skills/gamedev-modular-kit/SKILL.md)

## Assumptions
- Headless Blender `5.2 LTS` runs on macOS Apple Silicon with Metal Cycles GPU enabled (automatic CPU fallback if Metal is unavailable in a headless session).
- Unity `6.7 LTS` (`6000.7.0f1`) imports binary `.fbx` with relative external PBR textures and builds native `BoxCollider` / convex `MeshCollider` components from `UBX_` / `UCX_` children via `AssetImportEnforcer.cs`.

## Open Questions
- Exact URP water shader wave speed and specular tint will be tuned in Unity after Gate 3 imports `arch_water_plane.fbx`.

## Confidence
High (95%) for metric grid alignment, Blender `5.2` headless API compatibility, procedural PBR baking, and Unity `6.7` URP FBX import contract. Actual macOS Metal bake times and live Unity frame rates remain to be measured on hardware.
