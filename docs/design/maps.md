# Launch Maps (Multi-Level Arena Roster)

Nachos Rumble 2 ships with four compact, multi-dimensional arena maps inspired by classic Call of Duty layouts (**Nuketown**, **Rust**, **Hijacked**, and a larger vertical **Shipment**). This roster supersedes the single-plaza prototype and delivers fast engagements for 2 to 8 players across stacked vertical combat tiers.

All four maps share the frozen Mexican hillside favela low-poly style in [`art-direction.md`](art-direction.md) and reuse one shared modular architecture and prop kit.

## Map 1: Barrio Doble (Vertical Slice Hero Map)

- **Inspiration:** Call of Duty Nuketown x Mexican hillside favela street.
- **Footprint:** ~`45m x 32m` playable area (3 vertical tiers).
- **Vista:** [`map01_barrio_doble_nuketown.png`](../../assets-src/concept-art/maps/map01_barrio_doble_nuketown.png)
- **Tactical Radar Plan:** [`plan01_barrio_doble_nuketown.png`](../../assets-src/concept-art/maps/plan01_barrio_doble_nuketown.png)
- **Layout & Vertical Flow:**
  - **Spawns:** Symmetrical West Terracotta Townhouse (`SPAWN A`) and East Faded-Teal Townhouse (`SPAWN B`) with rear courtyard walls and ground-floor pass-through archways.
  - **Main Street (Center):** Flagstone cul-de-sac split by an angled dusty-teal pickup truck (`PICKUP`), a weathered ochre delivery van (`VAN`), stone plaza curbs, and barrel clusters.
  - **North Flank (Bridge Alley):** Stepped narrow alley crossed overhead by a Level 2 wooden `SKYBRIDGE` linking both upper house balconies.
  - **South Flank (Market Lane):** Fast close-quarters flank lined with striped-awning `MARKET STALLS` and stacked crate cover.
  - **Level 2 & Level 3:** Exterior stone stairs climb to opposing `WEST BALCONY` and `EAST BALCONY` sightlines, with ladders reaching exposed `LEVEL 3` rooftop perches.
- **Priority Role:** **Vertical Slice Map 1.** Build, playtest, and dress `Barrio Doble` completely before starting Maps 2 to 4.

## Map 2: Mirador Mezcal

- **Inspiration:** Call of Duty Rust x cliffside Mexican mezcal distillery and favela courtyard.
- **Footprint:** ~`38m x 38m` compact square arena (3 vertical tiers).
- **Vista:** [`map02_mirador_mezcal_rust.png`](../../assets-src/concept-art/maps/map02_mirador_mezcal_rust.png)
- **Tactical Radar Plan:** [`plan02_mirador_mezcal_rust.png`](../../assets-src/concept-art/maps/plan02_mirador_mezcal_rust.png)
- **Layout & Vertical Flow:**
  - **Centerpiece:** Three-story open dark-steel, timber, and terracotta-brick `CENTRAL TOWER` housing dual tarnished-copper mezcal tanks, surrounded by a Level 2 `CATWALK` ring and a Level 3 `TOP OVERLOOK` sniper platform.
  - **West Overlook:** Elevated Level 2 `WEST BALCONY` connected to the tower by an overhead `BRIDGE` and descending via wide stone `STAIRS` into the courtyard.
  - **North Flank:** Shaded stone `ARCH TUNNEL` underpass beneath a terraced favela lane.
  - **East & South Courtyard:** Sunlit flagstone arena dressed with mezcal `BARRELS`, stacked `CRATES`, striped market `STALLS`, and agave planters.
  - **Spawns:** Diagonal corner cover alcoves at `SPAWN A` (southwest) and `SPAWN B` (northeast).

## Map 3: El Barco Dorado

- **Inspiration:** Call of Duty Hijacked x coastal Mexican cruiser yacht anchored off a cliffside favela cove.
- **Footprint:** ~`52m x 20m` symmetrical three-lane vessel (3 vertical tiers including below deck).
- **Vista:** [`map03_el_barco_dorado_hijacked.png`](../../assets-src/concept-art/maps/map03_el_barco_dorado_hijacked.png)
- **Tactical Radar Plan:** [`plan03_el_barco_dorado_hijacked.png`](../../assets-src/concept-art/maps/plan03_el_barco_dorado_hijacked.png)
- **3D Blender Production Plan:** [`el-barco-dorado-3d-plan.md`](el-barco-dorado-3d-plan.md) (`37` modular `.fbx` meshes, `7` procedural PBR materials, `159` instances in [`placement.json`](../../tools/blender/el_barco_dorado/placement.json), plus 4 hero refs under [`assets-src/concept-art/maps/el_barco_dorado/`](../../assets-src/concept-art/maps/el_barco_dorado/)).
- **Layout & Vertical Flow:**
  - **Stern & Bow Spawns:** `SPAWN A` (West Stern) and `SPAWN B` (East Bow) framed behind raised Level 2 overlooks (`AFT BALCONY` and `BOW TERRACE` + `BRIDGE`) reached via twin exterior staircases.
  - **Main Deck (Center Lane):** Teak plank deck featuring a central striped-canopy `BAR KIOSK`, flanking crates and barrels, and a central `STAIR HATCH` leading below deck.
  - **Outer Flanks:** Narrow raised `NORTH DECK` and `SOUTH DECK` rail walkways with davit-hung `LIFEBOAT` cover.
  - **Below Deck Corridor:** Sub-deck `ENGINE ROOM` flank tunnel connecting the central hatch to stern and bow access ladders for stealth rotations.

## Map 4: Mercado Puerto

- **Inspiration:** Call of Duty Shipment scaled up with multi-level rooftop and skybridge combat inside a favela harbor market plaza.
- **Footprint:** ~`34m x 34m` high-tempo arena (2 full levels + climbable container roofs).
- **Vista:** [`map04_mercado_puerto_shipment.png`](../../assets-src/concept-art/maps/map04_mercado_puerto_shipment.png)
- **Tactical Radar Plan:** [`plan04_mercado_puerto_shipment.png`](../../assets-src/concept-art/maps/plan04_mercado_puerto_shipment.png)
- **Layout & Vertical Flow:**
  - **Container Grid:** Angled low-poly shipping containers (weathered dusty teal, terracotta, ochre, charcoal slate) arranged in a 3x3 layout with two central pass-through `OPEN CONTAINER` lanes and sloped wooden `RAMP` planks climbing onto `ROOFTOP` container cover.
  - **Perimeter & Skybridge:** Opposing two-story favela shopfronts on West and East edges with exterior stairs to `WEST BALCONY` and `EAST BALCONY`, linked across mid-plaza by an overhead timber-and-steel `SKYBRIDGE (LV2)`.
  - **Side Cover & Spawns:** Striped `MARKET STALLS` along side walls, a matte-ochre harbor `FORKLIFT` in the southeast lane, and diagonal corner cover at `SPAWN A` (northwest) and `SPAWN B` (southeast).

## Shared Modular Kit & Core Props

Every map pulls from one shared Blender Python architectural kit plus modular cover assets:

- **Modular architecture (Blender Python):** 3m wall slabs (terracotta, faded teal, warm ochre stucco), arched doorways, stone stairs, balcony railings, roof parapets, timber skybridge spans, flagstone and teak ground tiles.
- **Approved starter hero props (ready for image-to-3D):**
  1. [`prop01_favela_pickup_truck.png`](../../assets-src/concept-art/props/prop01_favela_pickup_truck.png)
  2. [`prop02_market_stall_awning.png`](../../assets-src/concept-art/props/prop02_market_stall_awning.png)
  3. [`prop03_mezcal_barrel_cover.png`](../../assets-src/concept-art/props/prop03_mezcal_barrel_cover.png)
  4. [`prop04_container_with_ramp.png`](../../assets-src/concept-art/props/prop04_container_with_ramp.png)

## Sources

- Approved map vistas and radar blueprints in [`assets-src/concept-art/maps/`](../../assets-src/concept-art/maps/)
- [`docs/design/art-direction.md`](art-direction.md)
- [`docs/design/14-maps.md`](14-maps.md)

## Assumptions

- All four maps obey the performance budget in [`docs/design/14-maps.md`](14-maps.md) (`<= 180` draw calls, `<= 400 MiB` resident memory, 120 FPS target at 1080p).
- Graybox playtesting of `Barrio Doble` validates lane widths, stair angles, and spawn sightlines before final prop dressing begins.

## Open Questions

- Exact spawn mask count (8 vs 12 spawn points per map) for 8-player free-for-all modes will be validated during `Barrio Doble` graybox bot testing.

## Confidence

High (90%) for layout identity, verticality, and shared kit reuse. Exact metric dimensions will be fine-tuned during playable graybox testing.
