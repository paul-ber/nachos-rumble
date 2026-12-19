# Vision Gate Evaluation Rubric

Run this rubric on every generated asset before showing it to the user. Evaluate the actual rendered pixels directly, never the prompt text.

## 1. Hard Gates (Any FAIL Blocks Delivery)

1. **Real 3D Perspective Depth and Non-Standee Poses:** Does the frame show genuine wide-angle 3D gameplay perspective (diagonal vanishing lines, foreground framing sweeping into midground and deep receding horizon)?
   - FAIL if the shot is a flat 1-point symmetrical theater corridor or shallow stage backdrop.
   - FAIL if any character stands front-facing toward the camera like a pasted cardboard cutout (in OTS third-person, the player must be viewed from behind; in first-person, players must sit small at 20m to 35m distance in angled motion or profile).
2. **Clean Low-Poly 3D Engine Shader (Not Ink-Outlined Comic, Not High-Poly AAA, Not Plastic Toy):** Does the scene use crisp low-polygon 3D forms with painterly matte real-time lighting?
   - FAIL if black 2D comic ink outlines (Borderlands cel linework), glossy Roblox/Playmobil vinyl plastic, or chibi squashed ratios appear.
   - FAIL if high-poly AAA micro-detail (rivets, bolts, windshield wipers, wrought-iron filigree, DSLR photogrammetry grime) appears.
3. **Rich Favela Identity and Functional Props (Never Sterile Graybox):** Do maps show warm paved surfaces (flagstone tiles, stone steps, terracotta paving, or teak yacht planks), layered weathered terracotta/teal/ochre favela architecture, and readable functional low-poly cover props (vehicles, containers, market stalls, striped awnings, barrels, crates, agave planters)?
   - FAIL if the arena collapses into an empty gray cement floor stripped of props and environmental character.
4. **Dramatic Directional Lighting and Atmospheric Depth:** Does low-angle golden sun cast deep cool indigo-slate shadows (~4:1 key-to-fill contrast across ~40% of surfaces) with atmospheric depth haze separating distant ridges or aqueducts?
   - FAIL if the image looks flatly lit, shadowless, neon-saturated, or washed in fake magenta/purple sky tint.
5. **Reference Fidelity, Metric Scale, and Technical Hygiene:** Do attached character and prop references keep exact outfits, silhouettes, 1:1 metric scale, and unified lighting? For standalone lookdev props, does the subject sit centered on flat 50% mid-gray with at least 15% empty margin on all four edges? For top-down plans, do all callouts and Elevation Legend colors match the layout with zero typos or contradictions? Is the image free of fake HUD, crosshairs, depth-of-field blur, or tilt-shift miniature blur?

## 2. Weighted Quality Score (100 Points, Pass Threshold >= 80)

| Criterion | Weight | Pass Anchor (4/5 or 5/5) |
| --- | --- | --- |
| 3D perspective & camera authenticity | 25 | Strong diagonal wide-angle convergence, clear foreground-midground-horizon depth, zero standees |
| Low-poly craft & favela material register | 25 | Clean low-poly facets with warm painterly matte Firewatch/Valorant surfaces, zero ink outlines |
| Functional props & vertical playability | 20 | Rich grounded cover props, clear combat lanes, unmistakable multi-level stairs/ramps/skybridges |
| Lighting & atmospheric separation | 20 | Crisp golden sun, deep cool indigo alley shadows, rich horizon depth haze |
| Scale, reference match & technical hygiene | 10 | Accurate 1.8m human scale, exact outfit/prop continuity, clean framing and spotless labels |

## 3. Decision Routing

- **ACCEPT:** All 5 Hard Gates PASS and total score >= 80. Deliver to user.
- **EDIT:** All structural gates PASS, one localized defect exists (for example, one mismatched legend label or stray banner). Run a targeted edit stating what changes and repeating preserved invariants.
- **REGENERATE:** Any Hard Gate FAILS (flat perspective, front-facing standee, comic ink outlines, sterile gray cement, high-poly rivets, flat lighting). Tighten the prompt contract before regenerating; never run the same prompt twice hoping for luck.
