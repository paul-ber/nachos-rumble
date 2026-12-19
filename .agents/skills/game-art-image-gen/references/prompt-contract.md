# Semantic Prompt Contract (Mexican Favela Low-Poly 3D)

Write every prompt using labeled blocks in fixed order. Keep deliverable, camera perspective, geometry budget, favela street life, and negative constraints separate from scene content.

## Block Order

1. `DELIVERABLE`: Exact artifact type, canvas size, and real-time PC game viewport mode.
2. `CAMERA & PERSPECTIVE`: Wide-angle FOV (95 to 100 degrees), exact camera position, diagonal vanishing lines, foreground-to-horizon scale falloff, sharp focus.
3. `CHARACTER PLACEMENT` (when present): Exact reference image mapping (`Image 1`, `Image 2`), real gameplay angle (`back.png` over-the-shoulder or angled 45-degree views at 20m to 35m distance), never front-facing cutouts.
4. `MAP ARCHITECTURE & PROPS`: Clean modular low-poly favela forms, vertical combat tiers, paved stone or timber ground, lived-in tactical props, and receding canyon or coastal horizon.
5. `GEOMETRY & PALETTE`: Low-poly simplicity, weathered Mexican favela 70/20/10 palette, painterly matte tonal mottling without high-poly clutter or ink lines.
6. `LIGHTING & DEPTH`: Low-angle late-afternoon golden sun (4:1 key-to-fill contrast), deep cool indigo-slate cast shadows across ~40% of surfaces, atmospheric depth haze separating far terrain.
7. `STRICT AVOID`: Concrete failure modes to block.

## Trigger Words to Ban in Prompts

Four failure boundaries exist. Ban all four sets in environment and prop prompts:

1. **Cartoon / Comic Ink / Toy Overshoot Triggers:**
   - `black ink outlines`, `Borderlands cel lines`, `chunky`, `oversized`, `cartoon`, `comic`, `playful`, `whimsical`, `diorama`, `miniature`, `tilt-shift`, `action pose`, `muzzle flash`, `vaulting`, `key art`, `concept illustration`, `shiny plastic`, `chibi`.
2. **Sterile Graybox Overshoot Triggers:**
   - `empty gray concrete yard`, `bare cement floor`, `featureless graybox`, `blank industrial blocks`.
3. **High-Poly AAA Micro-Detail Triggers:**
   - `rivets`, `bolts`, `welds`, `windshield wipers`, `wrought-iron scrollwork`, `ornate foliage`, `peeling paint layers`, `door hinges`, `micro-scratches`, `tubular mirrors`.
4. **Photoreal / Grime Overshoot Triggers:**
   - `photorealistic`, `photograph`, `DSLR`, `photogrammetry`, `derelict`, `junkyard`, `heavy rust`, `mud crust`, `cracked asphalt weeds`, `gritty military realism`.

Use the dead-center **Mexican Favela Low-Poly 3D** vocabulary instead:

- `raw unedited 3D PC shooter gameplay screenshot`, `clean low-polygon 3D game architecture`, `stacked weathered terracotta, faded dusty turquoise-teal, and warm ochre stucco favela townhouses`, `warm worn flagstone paving` (or `weathered teak timber deck planks`), `stepped stone staircases`, `wooden plank suspension bridges`, `weathered striped canvas shade awnings`, `timber market stalls`, `boxy wooden cargo crates`, `weathered mezcal barrels`, `faceted terracotta agave pots`, `clean angular low-poly vehicles and shipping containers`, `broad painterly matte tonal variation (Firewatch + Valorant low-poly planes)`, `low-angle golden sun with 4:1 key-to-fill contrast`, `deep cool indigo-slate alley shadows`, `golden Firewatch canyon aqueduct haze`, `95 to 100 degree wide-angle FOV`, `strong 3-point diagonal perspective convergence`, `zero 2D black comic ink outlines`.

## Camera and Character Pose Rules (No Flat Stage, No Standees)

- **Never use a flat 1-point symmetrical street corridor.** Always place the camera on a diagonal off-center corner or elevated balcony overlook so foreground railings and walls sweep past the frame edge toward an off-center vanishing point.
- **Never attach `front.png` for in-map characters.** Front views create pasted cardboard cutouts facing the lens.
- **Over-the-Shoulder Third-Person (Template A):** Pass `back.png` for the foreground player in the lower-left third (knees-up from behind, back turned to camera, aiming across the arena) and `front_left_45.png` or `front_right_45.png` for distant enemies at 22m to 35m combat scale.
- **First-Person Wide 100 FOV (Template B):** Place the camera at 1.7m eye height on an upper corner balcony looking diagonally down into the arena. Pass angled 45-degree character references placed small at 20m to 35m distance in motion or profile. Omit floating first-person hands and HUD.
- **High Diagonal 3/4 Overview (Template C):** Place the camera ~18m up at a map corner tilted 35 degrees downward in crisp 3-point perspective across the entire multi-level compound toward distant hazy terrain. Omit characters so architecture, props, and elevation read cleanly.

## Cross-Asset Reference Conditioning Rule

To keep standalone props and map vistas 100% consistent:
- Either approve the standalone prop render first (`>= 15%` empty 50% mid-gray studio margin on all four edges) and pass it into the map vista, OR extract an approved hero prop directly from a locked map vista by passing the map vista as `Image 1` and instructing the model to isolate ONLY that prop on a flat 50% mid-gray studio backdrop.

## Template A: Over-the-Shoulder Third-Person Vista (`1536x1024`)

```text
DELIVERABLE: Raw unedited 3D PC third-person shooter gameplay screenshot (1536x1024), framed with an over-the-shoulder third-person camera at wide 95-degree FOV and strong 3D perspective depth.
CAMERA & PERSPECTIVE: Camera sits behind and to the right of the player shoulder on an elevated second-story favela balcony terrace, looking diagonally down across a stepped flagstone street toward opposing terraced buildings and a receding canyon aqueduct horizon.
PLAYER & ENEMY PLACEMENT: Foreground player (Image 1, exact back view seen from behind) sits in the lower-left third, knees-up with back turned to camera, aiming a simple matte dark-gunmetal rifle across the street. Distant enemy (Image 2, angled reference) appears small at ~25m combat distance on an opposing upper balcony, moving sideways.
MAP ARCHITECTURE & PROPS: [Multi-level weathered terracotta, faded teal, and warm ochre favela buildings, exterior stone stairs, wooden skybridge, angled low-poly cover vehicles or containers, striped canvas market stalls, stacked wooden crates, mezcal barrels, faceted terracotta agave pots, warm flagstone or teak deck paving.]
GEOMETRY, SURFACES & LIGHTING: Clean low-poly 3D geometry with zero rivets, bolts, or black 2D comic outlines. Painterly matte Firewatch/Valorant surfaces under low-angle golden sun (4:1 key-to-fill contrast) slicing deep cool indigo-slate shadows across 40% of ground and walls, with golden atmospheric canyon haze.
STRICT AVOID: black 2D comic outlines, empty bare gray cement ground, front-facing character standees, flat 1-point corridor, glossy Roblox plastic, chibi vehicles, high-poly rivets or wipers, DSLR photo noise, depth-of-field blur, HUD, crosshair, text.
```

## Template B: First-Person Wide 100 FOV Vista (`1536x1024`)

```text
DELIVERABLE: Raw unedited 3D PC first-person shooter gameplay screenshot (1536x1024), framed with a wide 100-degree FOV first-person spectator camera showing steep 3-point perspective depth and multi-level vertical combat sightlines.
CAMERA & PERSPECTIVE: Camera sits at 1.7m eye level at the corner of an elevated stucco balcony walkway, angled diagonally down stone steps into a sunken flagstone courtyard and up toward a central vertical landmark and hazy canyon horizon. No floating gun or hands.
DISTANT PLAYERS: Fighter 1 (Image 1, angled view) sprints small at ~22m distance across the lower courtyard around barrels and crates. Fighter 2 (Image 2, angled view) holds an angle sideways small at ~30m distance on a high catwalk.
MAP ARCHITECTURE, PROPS, GEOMETRY & LIGHTING: [Same Mexican favela low-poly 3D architecture, lived-in tactical props, warm stone/timber paving, 4:1 golden sun/indigo shadow contrast, and atmospheric canyon haze as Template A.]
STRICT AVOID: black 2D comic outlines, bare empty gray cement, close front-facing standees, floating weapon or hands, flat symmetrical hallway, glossy plastic, high-poly rivets or bolts, DSLR noise, depth-of-field blur, HUD, crosshair, text.
```

## Template C: High Diagonal 3/4 Elevated Overview (`1536x1024`)

```text
DELIVERABLE: Raw unedited 3D PC game-engine elevated map flythrough screenshot (1536x1024), framed from a high diagonal 3/4 wide-angle perspective camera (~18m up at one corner, tilted 35 degrees down in 3-point perspective) showing the entire multi-level arena and surrounding favela skyline.
CAMERA & PERSPECTIVE: Strong diagonal architectural perspective across the full compact compound toward hillside favela rooftops, canyon cliffs, and distant stone aqueduct in golden haze. Pure environment overview with zero characters.
MAP ARCHITECTURE, PROPS, GEOMETRY & LIGHTING: [Same Mexican favela low-poly 3D architecture, angled containers/vehicles, ramps, skybridges, striped market stalls, barrels, crates, agave pots, warm flagstone paving, and 4:1 directional sun/shadow lighting as Template A.]
STRICT AVOID: characters, people, black 2D comic ink outlines, flat orthographic top-down view, bare gray concrete yard, miniature tilt-shift blur, glossy Roblox plastic, high-poly rivets or bolts, DSLR photogrammetry, HUD, text, labels.
```

## Template D: Standalone Low-Poly 3D Prop Lookdev Asset (`1024x1024`)

```text
DELIVERABLE: Single isolated game-ready low-poly 3D prop lookdev render (1024x1024) inside a neutral 50% studio mid-gray seamless backdrop (#808080), ready for image-to-3D.
PROPORTIONS & LOW-POLY GEOMETRY: True 1:1 metric proportions and crisp faceted low-polygon silhouette for [OBJECT], matching Image 1 when extracted from a locked map vista. Clean planar wood, painted metal, canvas, or terracotta construction with zero rivets, bolts, wipers, or black 2D ink outlines.
SURFACES & PALETTE: Warm painterly matte Firewatch/Valorant finish matching the approved favela palette (faded dusty teal, weathered terracotta, warm ochre, aged timber) with subtle edge wear.
LIGHTING & FRAMING: Clean 3/4 perspective view centered with at least 15% empty mid-gray margin on all four edges and a subtle soft ground contact shadow directly underneath. Remove all surrounding ground, buildings, sky, and characters.
STRICT AVOID: cropped edges, busy background, street tiles, sky, characters, black comic outlines, chibi proportions, glossy plastic toy finish, high-poly rivets or bolts, text, labels, watermarks.
```

## Template E: Top-Down Tactical Level Design Plan (`1024x1024`)

```text
DELIVERABLE: Clean competitive FPS/TPS level-design top-down tactical map blueprint (1024x1024) modeled after Counter-Strike and Call of Duty radar callout schematics on a dark-charcoal coordinate grid (#182028).
LAYOUT: Strict 90-degree flat orthographic top-down projection with solid structural walls, clear 3-lane flow, balanced SPAWN A / SPAWN B badges, directional stair and ramp arrows, accurate elevation color coding (Ground sand-tan, Cover slate/rust, Level 2 balconies/skybridges teal, Level 3 rooftops or Below-Deck inset terracotta), readable uppercase English labels with zero typos, a compact Elevation Legend matching every color used in the map, and a 10m scale bar.
STRICT AVOID: 3D perspective tilt, isometric buildings, realistic textures, cartoon art, misspelled or contradictory legend labels, overlapping text.
```
