---
name: game-art-image-gen
description: Plan, prompt, generate, vision-evaluate, and iterate game-ready 3D environment concepts, tactical map plans, and isolated prop renders for Nachos Rumble 2 without drifting into cartoon, comic, or toy aesthetics. Use for any concept art, visual target frame, map vista, tactical blueprint, material swatch, or standalone 3D prop reference before modeling in Blender or running image-to-3D.
---

# Game Art Image Generation

Treat image generation as a gated asset-production loop, never a one-off prompt. Never deliver an uninspected image to the user.

## Core Loop

```text
PLAN CONTRACT -> COMPILE SEMANTIC PROMPT -> GENERATE -> TECHNICAL CHECK -> VISION GATE -> ITERATE OR DELIVER
```

1. **Plan the asset contract** before generating:
   - Asset family: `environment-vista`, `tactical-plan`, `isolated-prop`, `material-board`, or `character-concept`.
   - Canvas size and aspect ratio (`1536x1024` for 16:10/widescreen gameplay vistas and sheets, `1024x1024` for top-down plans and standalone props).
   - Camera and scale contract (metric scale, FOV, horizon, ground line).
   - Hard gates and weighted quality criteria (see [evaluation-rubric.md](references/evaluation-rubric.md)).
2. **Compile one semantic prompt** using the locked blocks in [prompt-contract.md](references/prompt-contract.md). Never stack cartoon buzzwords or cinematic poster poses onto gameplay scenes.
3. **Generate small batches first.** Lock one Visual Target (1 to 3 representative shots) and pass the Vision Gate before generating full sets of maps or props.
4. **Run technical checks** (valid PNG, exact pixel dimensions, no zero-byte outputs, clean crop margins).
5. **Run an isolated Vision Gate review** (subagent or vision pass) against every hard gate in [evaluation-rubric.md](references/evaluation-rubric.md).
   - Any failed hard gate blocks delivery regardless of overall polish.
   - Choose the cheapest fix: localized edit for one flaw, full regeneration with revised prompt contract for global style, scale, or camera failure.
6. **Hand off to 3D production** after user approval:
   - Skip multi-view turnarounds for standard props and single-image 3D workflows (`VecShape -> Direct3D-V3 / Hi3D -> WTiVo -> UltraTex`).
   - Generate multi-view orthographic sheets only when validating an asymmetric hero character or coding exact Blender Python dimensions.
   - Route modular architecture and simple geometric props to headless Blender Python; route characters and sculptural hero props to the ComfyUI pipeline in `docs/design/3d-asset-pipeline.md`.

## Non-Negotiable Visual Rules (Anti-Cartoon PBR Standard)

These rules match the established character art craft (heroic 1:6.5 to 1:7 human anatomy, realistic micro-textured PBR fabric/leather/metal, 70/20/10 value budget, tight mechanical bevels):

1. **1:1 Real-World Scale and Proportions.** Use real metric dimensions: 3m building floors, 1.8m human scale, full-length vehicle wheelbases with mirrors, wipers, hinges, and panel seams, true 20ft shipping container aspect ratio (~2.5:1 length-to-height). Never generate squashed, chibi, stubby, or Playmobil-style miniatures.
2. **70/20/10 Grounded PBR Surface Budget.** Keep 70% of environment surfaces desaturated and sun-bleached with real PBR micro-grain (cracked dusty stucco, pale worn cobbles, faded asphalt, oxidized steel, rough weathered timber). Keep muted painted architecture at 20%, and vivid folk accents or lane markers at 10%. Never flood scenes with 90%+ candy saturation.
3. **Unedited Real-Time 3D Engine Viewport Framing.** Frame gameplay vistas as raw, unedited screenshots captured inside a real-time 3D engine (Unity URP / Unreal Engine 5, 75 to 90 degree horizontal FOV, sharp front-to-back focus, zero cinematic depth-of-field blur, zero poster poses, zero muzzle flashes, zero comic action bursts). Place reference characters in calm grounded stances for scale verification.
4. **Physically-Based Daylight and Roughness Separation.** Use crisp directional sunlight (midday or clear late afternoon), real-time shadow maps, cool slate-blue sky bounce in shadows, and clear roughness contrast (chalky matte plaster next to satin painted metal and oxidized brass/copper). Never use purple-magenta sunset washes, glowing daytime lanterns, or universal orange rim glow.
5. **Authentic Industrial Hardware, Restrained Folk Motifs.** Ground every prop and weapon in real structural hardware (rivets, bolts, welds, matte gunmetal and polymer receivers with brass trim). Keep painted folk accents sparse, weathered, and chipped. Never stamp repeating glossy clip-art flowers, tacos, or stickers across surfaces.

## References

- [prompt-contract.md](references/prompt-contract.md): Semantic prompt structure, locked real-time PBR blocks, forbidden trigger words, and templates by asset family.
- [evaluation-rubric.md](references/evaluation-rubric.md): Hard gates, weighted scoring anchors, and defect-to-action routing.
