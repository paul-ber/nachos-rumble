# Visual Art Direction (Frozen)

Nachos Rumble 2 uses a **mature, grounded low-poly 3D** visual style set in sunlit Mexican hillside favelas, cliffside distilleries, and coastal harbors. The target sits at the intersection of **Firewatch**, **Valorant**, and **Fortnite low-poly readability**, matched to the expressive **SSX-inspired fighter roster**.

This document freezes the visual contract for all maps, props, characters, shaders, and concept art.

## 1. Visual Pillars

1. **Clean low-poly 3D geometry (never high-poly clutter, never plastic toys):**
   - Build architecture and props from crisp planar stucco slabs, stepped stone blocks, straight timber and matte-steel beams, boxy crates, faceted terracotta pots, and angular simplified cliffs.
   - Ban high-poly micro-detail: no rivets, bolts, welds, windshield wipers, wrought-iron filigree, individual pebbles, or noisy photogrammetry grime.
   - Ban cartoon and comic drift: no black 2D ink outlines (no Borderlands cel lines), no chibi or squashed vehicles, no glossy vinyl toy plastic, and no clip-art icons.
2. **Dense hillside favela identity (never bare gray cement):**
   - Ground planes use warm worn flagstone tiles, stepped stone alleys, terracotta plaza paving, or weathered teak yacht planks.
   - Streets feel lived-in through functional low-poly cover and set dressing: faded striped canvas sun-shade awnings, timber market stalls, wooden crates, mezcal barrels, faceted terracotta agave pots, utility vehicles, roof ladders, wooden suspension bridges, water tanks, and hanging utility cables.
3. **70 / 20 / 10 weathered favela palette:**
   - **70% architectural base:** sun-baked pale ochre, warm dusty terracotta, weathered sand plaster, worn flagstone, and warm brown timber with broad soft painterly tonal mottling.
   - **20% weathered paint and steel:** faded dusty turquoise-teal stucco, dark charcoal-slate steel, tarnished copper, and muted rust-ochre trim.
   - **10% focal accents and fighters:** character outfits, red-and-cream striped awnings, and subtle faded geometric wall bands so player silhouettes read instantly at 20m to 40m combat distance.
4. **Dramatic 4:1 directional sun and cool alley shadows:**
   - Low-angle late-afternoon golden sunlight slashes diagonally across multi-level streets.
   - Cast shadows fill ~40% of ground and wall area in deep cool indigo-slate ambient bounce.
   - Warm golden Firewatch atmospheric depth haze separates foreground rooftops, midground combat lanes, and distant canyon mesas or stone aqueduct arches.

## 2. Approved Visual Targets

| Target | Purpose | Asset |
| --- | --- | --- |
| Map 1 Vista | Over-the-shoulder 3rd-person (95 FOV), Nuketown favela street | [`map01_barrio_doble_nuketown.png`](../../assets-src/concept-art/maps/map01_barrio_doble_nuketown.png) |
| Map 2 Vista | Wide 1st-person overlook (100 FOV), Rust cliffside distillery | [`map02_mirador_mezcal_rust.png`](../../assets-src/concept-art/maps/map02_mirador_mezcal_rust.png) |
| Map 3 Vista | Over-the-shoulder 3rd-person (95 FOV), Hijacked coastal yacht | [`map03_el_barco_dorado_hijacked.png`](../../assets-src/concept-art/maps/map03_el_barco_dorado_hijacked.png) |
| Map 4 Vista | High diagonal 3/4 overview, Vertical Shipment harbor yard | [`map04_mercado_puerto_shipment.png`](../../assets-src/concept-art/maps/map04_mercado_puerto_shipment.png) |
| Prop Lookdev 1 | Low-poly weathered dusty-teal pickup truck cover | [`prop01_favela_pickup_truck.png`](../../assets-src/concept-art/props/prop01_favela_pickup_truck.png) |
| Prop Lookdev 2 | Low-poly striped-awning timber market stall + agave pot | [`prop02_market_stall_awning.png`](../../assets-src/concept-art/props/prop02_market_stall_awning.png) |
| Prop Lookdev 3 | Low-poly mezcal barrel, crate, and terracotta planter cluster | [`prop03_mezcal_barrel_cover.png`](../../assets-src/concept-art/props/prop03_mezcal_barrel_cover.png) |
| Prop Lookdev 4 | Low-poly open dusty-teal shipping container + wooden roof ramp | [`prop04_container_with_ramp.png`](../../assets-src/concept-art/props/prop04_container_with_ramp.png) |

## 3. Metric Scale and Polygon / Texture Budgets

Strict 1:1 real-world proportions keep third-person and first-person cameras readable:

- **Player height:** `1.8m` (eye height `1.65m` to `1.7m`).
- **Story height:** `3.0m` to `3.5m` per building floor; doorways `2.2m` tall x `1.2m` wide.
- **Waist cover:** `1.1m` tall; head-glitch cover `1.4m`; full crouch-clear cover `1.6m`+.
- **Low-poly triangle budgets (LOD0):**
  - Small props (crates, barrels, agave pots): `150` to `500` tris.
  - Medium props (market stalls, barriers, kiosks): `800` to `1,800` tris.
  - Hero cover props (pickup truck, delivery van, open container + ramp, forklift): `1,500` to `3,500` tris.
  - Modular building pieces (wall slabs, arches, stairs, balcony modules): `100` to `800` tris each.
  - Playable fighters (rigged Humanoid): `8,000` to `15,000` tris (clean silhouette, readable sombrero/outfit details).
- **Texture targets (Unity 6.7 LTS URP):**
  - Modular architecture: shared `1024x1024` or `2048x2048` tileable trim sheets and painterly matte plaster/flagstone/timber textures (Albedo + Roughness/Metallic packed + light Normal).
  - Hero props and fighters: `1024x1024` (up to `2048x2048` for player fighters).
  - Keep texel density consistent (~256 px/m for environment architecture, ~512 px/m for characters and held weapons).

## 4. Concept Generation and QA Rules

All future concept art and prop lookdev renders must follow [`.agents/skills/game-art-image-gen/SKILL.md`](../../.agents/skills/game-art-image-gen/SKILL.md):

- Use wide-angle 3D gameplay perspective (`95` to `100` FOV diagonal framing) and never flat 1-point corridor stages or front-facing character cutouts.
- Isolate standalone props on a flat 50% neutral mid-gray studio backdrop with at least 15% empty margin on all four edges so they feed cleanly into image-to-3D.
- Pass all five Hard Gates in [`.agents/skills/game-art-image-gen/references/evaluation-rubric.md`](../../.agents/skills/game-art-image-gen/references/evaluation-rubric.md) before saving any new visual target.

## Sources

- Approved visual targets in [`assets-src/concept-art/`](../../assets-src/concept-art/)
- [`docs/00-intent/vision.md`](../00-intent/vision.md)
- [`docs/design/15-performance.md`](15-performance.md)
- [`docs/design/17-content.md`](17-content.md)

## Assumptions

- Unity 6.7 LTS URP renders all arenas at 120 FPS (1080p) on mid-range desktop hardware using modular batching, directional baked/mixed lighting, and linear atmospheric fog.
- First-person and third-person over-the-shoulder cameras both operate inside the same metric kit.

## Open Questions

- Exact URP tonemapping curve (ACES vs Neutral) and ambient shadow tint values will be tuned once the first graybox-to-dressed pass of `Barrio Doble` renders live in Unity.

## Confidence

High (95%) for visual direction, palette, lighting, and prop language, backed by 12 owner-approved target renders. Live Unity shader values remain to be calibrated on hardware.
