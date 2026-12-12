# Old Project Forensic Audit: `paul-ber/projetS2` (Nachos Rumble)

**Audit Date:** 2026-12-12  
**Audited Repository:** `paul-ber/projetS2` (read-only forensic inspection)  
**Target Project:** Nachos Rumble 2 (Unity 6 URP, public open repository)

---

## 1. Executive Summary

`paul-ber/projetS2` is a student-built multiplayer first-person arena shooter originally created in **Unity 2020.3.23f1** (Built-in Render Pipeline, Linear color space) under the team name **Los Successos** (`productName: Nachos Rumble`, `bundleVersion: 0.1`). It used **Photon Unity Networking (PUN 2 v2.40)** for online room-based multiplayer lobbies and combat.

At its core, the game is a fast, tongue-in-cheek Free-for-All (FFA) deathmatch where stylized low-poly Mexican-themed fighters wearing sombreros and mustaches battle with three hitscan firearms (Desert Eagle pistol, AK-47 automatic rifle, and Dragunov one-shot sniper) inside a sunlit desert/village arena decorated with oversized burritos, adobe houses, towers, wells, palm trees, and mountain walls. The first player to reach **5 kills** (`scoreToWin: 5`) wins the match.

What made `projetS2` memorable and fun was not technical polish—many systems were prototyped or incomplete, and the repo contains unoptimized third-party packs—but its **absurdist, lighthearted arcade tone**: sombrero-and-mustache silhouettes, giant burrito/taco props, snappy one-shot sniper scope duels, an original Mexican-themed FL Studio menu track, comic sound cues (fall deaths, death "oof" cue, kill feed with weapon/fall icons), and instant room-based pick-up-and-play FFA rounds with friends.

**Updated after owner review.** Paul confirmed creating the character, hat and mustache in Blender and asked to keep them. Paul also confirmed ownership and Blender authorship of the 11 game models. All 14 files are listed in the [asset manifest](../../assets/manifest.yaml). Export software and node names alone cannot establish authorship. Exclude third-party animation packs, ripped sounds, restricted fonts and mixed-source environments.

---

## 2. Gameplay & Tone Inventory

All items below are documented purely as **conceptual design references** to carry forward into Nachos Rumble 2. No code from `paul-ber/projetS2` will be copied or ported.

### Game Modes & Match Flow
- **Lobby & Room Browser (`StartMenus.unity`):** Username entry with validation popup, create/join named rooms, live room list, waiting room player list with host-only Start Game button, and host migration support.
- **Free-for-All Deathmatch (`Game.unity`):** Players spawn at randomized spawn points, fight with 100 HP, respawn immediately upon death, and race to a target kill count (`scoreToWin = 5` in the original, easily configurable for longer matches). Reaching the win threshold triggers a match-end screen (`"{Nickname} won the game !"`) before returning to the menu.
- **Prototype Bot / AI Concept (`AIController.prefab`, `AIManager.prefab`):** An early NavMesh-based bot prototype existed in the project (intended to chase the nearest player and exchange damage), though comments note it was unfinished/buggy (slope traversal, collision/hit detection issues). Carrying the *concept* forward as optional practice/fill bots is worthwhile if scoped later.

### Weapons & Combat Feel
Three distinct weapons were wired into `PlayerController.prefab` (using ScriptableObject-style stat data in `Assets/Items/Guns/`):

| Weapon Slot | Model Used in `projetS2` | Role | Damage | Fire Rate | Spread | Aiming / Special |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Slot 0: Pistol | Desert Eagle | Semi-auto sidearm | 34 (3-shot kill) | 3 shots/s | 5 | Hip-fire only |
| Slot 1: Rifle | AK-47 | Full-auto primary | 30 (4-shot kill) | 9 shots/s | 9 | Right-click ADS (FOV zoom + animation) |
| Slot 2: Sniper | Dragunov | High-risk one-shot rifle | 100 (1-shot kill) | 0.5 shots/s | 2 | Right-click full-screen scope overlay, hides HUD & weapon camera, tight FOV zoom |

- **Combat Mechanics Worth Preserving Conceptually:**
  - Weapon switching via number keys/scroll wheel with synced third-person equipped weapon visibility.
  - Dedicated weapon render layer (`Weapons`) / weapon camera to prevent first-person gun clipping through walls.
  - Instant hitscan shots with bullet impact VFX + bullet hole decals at hit normals.
  - Fall damage / environmental death detection (fall speed threshold + dedicated fall icon in the kill feed).
  - First-person movement with walk, sprint, jump, air control multiplier, and mouse look with adjustable sensitivity.
  - Local player body set to shadow-only (`ShadowOnly`) so players see their own sombrero/body shadow without blocking the first-person camera.

### Map & Visual Theme
- **Sunlit Desert / Mexican Village Arena (`Game.unity` + `Environment.fbx`):** An enclosed outdoor arena ringed by low-poly mountains and fences, featuring adobe-style houses, watchtowers, a central well (`Puits`), palm trees, rocks, wooden barrels, hanging lamps, colorful cloth/towels, and comedic oversized burrito props (`Buritos`).
- **Stylized Skybox & Bright Palette:** Warm daytime stylized gradient sky (`Day3.mat` in menu, `Day6.mat` in game) with high readability and flat/low-poly color blocking.
- **Character Silhouette:** Low-poly humanoid fighter sporting a wide sombrero with decorative bands and a bold mustache—immediately readable at FPS distances and central to the game's humor.

### UI & Player Feedback
- **In-Game HUD:** Bottom-left health bar + numeric HP + username; top-left kills/deaths counter; center crosshair (hidden while scoped); full-screen sniper scope overlay.
- **Kill Feed:** Top-right queued notifications showing killer, weapon icon (or fall-death icon), and victim, with timed fade-out.
- **Connection Log:** Timestamped `[HhMmSs]` join/leave feed with queue cap and fade-out.
- **Tab Scoreboard:** Live player list showing kills/deaths per player.
- **Settings / Pause Menu:** Master volume (AudioMixer), mouse sensitivity slider, graphics quality preset, resolution dropdown, fullscreen toggle, and quit room/game buttons.
- **Local Profile Persistence (Planned):** JSON-based local username and lifetime kills/deaths tracking (`PlayerData` concept).

### Audio & Humor Elements
- **Original Menu Theme Concept:** Upbeat Mexican-inspired background music (`Mexican_musique_WIP (1).mp3`, created in FL Studio 20 in 2022) sets a playful, fiesta-like mood immediately on launch.
- **Comedic Audio Cues:** Iconic, punchy, slightly absurd death and spawn sound cues (in `projetS2` these were placeholder copyrighted rips—Minecraft death sound and a YouTube-ripped spawn sound—so Nachos Rumble 2 should replace them with original or CC0 comedic equivalents that preserve the punchy humor).
- **Spatialized 3D Gunfire:** Networked 3D spatial audio for distant gunfire so players can locate fights by ear.
- **Branding & Micro-Humor:** Nacho-chip cursor (`NachosCursor.png`), pixel taco icon (`Pixel tacos.png`), studio logo (`LSLogo.png` for Los Successos), and bold fiesta-style title logo (`Game Logo.png`, `LogoFULL.png`).

---

## 3. Complete Asset Inventory & Provenance Audit

### Audit Verdict Legend
- **`Redistributable`**: Verified permissive/open-source license (e.g., OFL, MIT, CC0) or verified clean-room original work with clear rights to publish in a public repo.
- **`Do Not Redistribute`**: Confirmed third-party copyrighted asset, Unity Asset Store EULA package, Mixamo raw file, personal-use-only font, or ripped commercial game/YouTube audio that **cannot** be committed to a public repository.
- **`Unknown — Treat as Do Not Redistribute`**: Missing license/author documentation, unclear origin, or mixed provenance; must be treated as non-redistributable until written clean-room authorship/licensing is proven.

### 3.1 Character Skins, Accessories & Animations (High Priority)

| Asset Path (relative to `projetS2`) | Category | Format | Size / Specs | Identified Origin / Provenance | License Status | Public-Repo Redistributability | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `nachos_rumble/Assets/OtherAssets/Player.fbx` | Character Skin (Active Player Mesh) | Binary FBX v7400 | 604 KB; 1,368 verts / 1,308 polys / 2,592 tris; 6 sub-meshes (`model:polySurface2`, `pCylinder1/2`, `pCube2`, `polySurface4/6`); 8 materials (`model:Shirt`, `model:hat`, `model:Pants`, `model:HatLinesI`, `model:skin`, `model:Mustach`, `lambert5/6`); 41-bone Humanoid rig (`Root_M`, `Spine1_M`, `Scapula_R/L`, etc.) | Paul, Blender (owner confirmation) | Original-Author, all rights reserved | **Redistributable by the owner in this project** | Blender 3.0.0 export. Kept unchanged. |
| `nachos_rumble/Assets/OtherAssets/PlayerAnimations/xbot.fbx` | Character Skin (Unused Reference Mannequin) | Binary FBX v7700 | 1.96 MB; 24,746 verts / 25,342 polys / 49,112 tris; 2 meshes (`Beta_Joints`, `Beta_Surface`); 67 `mixamorig:*` bones | **Adobe Mixamo** (standard X-Bot mannequin) | Adobe Mixamo Terms of Use (royalty-free in compiled games; raw file redistribution prohibited) | **Do Not Redistribute** | FBX binary contains 246 `Mixamo` strings (`Mixamo, Inc.`), 239 `mixamorig:` bone names, `mixamo.com` anim stack. Not referenced by any scene or prefab. |
| `nachos_rumble/Assets/OtherAssets/PlayerAnimations/*.fbx` (9 files: `Idle.fbx`, `Walk Forward/Backward/Left/Right.fbx`, `Run Forward/Backward/Left/Right.fbx`) | Character Animations | Binary FBX v7700 | 236 KB–429 KB each; 0 verts (animation-only); 41 bones (`Root_M`... matching `Player.fbx`); Humanoid rig (32 mapped bones) | **Adobe Mixamo** (`mixamo.com`) retargeted onto `Player.fbx` skeleton | Adobe Mixamo Terms of Use (prohibits distributing raw animation files in public repos / to non-team members) | **Do Not Redistribute** | Every clip contains `Mixamo, Inc.`, `FBX SDK 2020.2`, and `AnimStack: mixamo.com`. Referenced via `AnimatorController.controller` on `PlayerController.prefab`. |
| `nachos_rumble/Assets/OtherAssets/Hat + Mustache/Sombrero.fbx` | Character Accessory (Unused) | Binary FBX v7700 | 418 KB; 2,141 verts / 2,431 polys / 4,134 tris; 5 materials (`04 - Default.000` etc.); no rig | Paul, Blender (owner confirmation) | Original-Author, all rights reserved | **Redistributable by the owner in this project** | Maya 2019 export. Four local path fields removed from the copy. |
| `nachos_rumble/Assets/OtherAssets/Hat + Mustache/Mustache.fbx` | Character Accessory (Unused) | Binary FBX v7700 | 30 KB; 144 verts / 140 polys / 280 tris; 1 material (`01 - Default.005`); no rig | Paul, Blender (owner confirmation) | Original-Author, all rights reserved | **Redistributable by the owner in this project** | Maya 2019 export. Four local path fields removed from the copy. |

### 3.2 Weapons, Environment & VFX Models

| Asset Path (relative to `projetS2`) | Category | Format | Size / Specs | Identified Origin / Provenance | License Status | Public-Repo Redistributability | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `nachos_rumble/Assets/OtherAssets/3D Guns/` | Game models and palette | FBX, PNG | 11 gun models (484–3,082 triangles), 21 ammunition meshes, 32 prefabs, 4 materials, 572 × 428 palette | All 11 gun FBXs reference `Low Poly Guns`. Paul confirmed authorship of the 11 gun FBXs. | Original-Author for those 11 files | **Keep the 11 models only** | Three models used by the original player prefab. No license document found in the folder. |
| `nachos_rumble/Assets/OtherAssets/Environment.fbx` | Game Map / Arena Mesh | Binary FBX v7400 | 4.21 MB; 103,490 verts / 100,395 polys / 143,943 tris; 184 sub-meshes; 247 materials; Generic rig (0 bones) | **Contaminated Blender 3.0.0 Kitbash** combining **LowPoly Environment Pack** (Unity Asset Store), external Maya/Unreal/Google Poly/Sketchfab props, and student edits | Mixed / Proprietary third-party meshes baked into single FBX | **Do Not Redistribute** | Sub-meshes include exact `LowPoly Environment Pack` names including its typo (`Mounting_2`, `Mounting_3`, `Grass_1`, `Rock_6`, `Tree_2`), Unreal/Asset Store-style `M_House_Wall_Out`/`M_Towel_Yellow`/`M_Vase`, Maya `lambert3SG`/`blinn1SG`, Material Design hex material names (`F44336`, `4CAF50`), and French student names (`Puits`, `GrosArbresamere`, `Buritos`). |
| `nachos_rumble/Assets/OtherAssets/LowPoly Environment Pack/` (31+ FBXs, prefabs, 43 mats, 3 demo scenes) | Environment Prop Pack | Binary FBX v7400 + Unity Prefabs | 18 KB–45 KB per FBX (Blender 2.78 exports; trees, bushes, rocks, logs, plants, terrain, mountains) | **Unity Asset Store: "LowPoly Environment Pack"** by **k0rveen** (Package #99479) | Standard Unity Asset Store EULA (free download; prohibits redistributing raw assets in public repos) | **Do Not Redistribute** | Exact folder structure, `Mounting_1..3` typo, `Demo 1..3.unity`, and 31 low-poly meshes match k0rveen's Unity Asset Store listing. |
| `nachos_rumble/Assets/OtherAssets/JMO Assets/WarFX/` & `Cartoon FX Easy Editor/` | VFX Pack (Muzzle Flashes, Bullet Impacts, Explosions, Shaders, Demo M4) | Prefabs, 70+ TGA/PNG (64×64 to 512×512), 11 `.shader`, 4 `.fbx` | Desktop + Mobile particle textures (mostly POT 128×128 / 256×256); legacy CG shaders | **Unity Asset Store: "War FX" v1.8** & **Cartoon FX Easy Editor** by **Jean Moreno** (Package #5669) | Standard Unity Asset Store EULA (author FAQ explicitly states assets cannot be included in open-source repos) | **Do Not Redistribute** | `!WarFX Readme.txt` (`© 2019 - Jean Moreno`) and `CartoonFX Easy Editor Readme.txt` (`© 2017 - Jean Moreno`). `WFX_BImpact Dirt + Hole` and `SoftBody + Hole` are referenced in `PlayerController.prefab`. |
| `nachos_rumble/Assets/OtherAssets/Skybox/` (`Customizable Skybox Documentaion.pdf`, `Stylized Sky.shader`, 20 `.mat`) | Skybox Shader & Materials | Shader + `.mat` + PDF | 1 Built-in CG shader (`Stylized/Sky`), 20 sky presets (`Day1–7`, `Morning1–4`, `Night1–4`, `Sunset1–5`) | **Unity Asset Store: "Customizable skybox"** by **KM Key Mouse** (Package #174576) | Standard Unity Asset Store EULA (free; cannot redistribute in public repos) | **Do Not Redistribute** | Matches KM Key Mouse's Asset Store package (`Customizable Skybox Documentaion.pdf` created 2020-07-05, `Stylized Sky` folder & `Stylized/Sky` shader). `Day3.mat` and `Day6.mat` used in scenes. |

### 3.3 2D Art, UI, Icons & Fonts

| Asset Path (relative to `projetS2`) | Category | Format | Size / Specs | Identified Origin / Provenance | License Status | Public-Repo Redistributability | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `nachos_rumble/Assets/OtherAssets/2DAssets/Health-Bar-master/` | UI Health Bar Sprites & Tutorial Project | PNG + Unity ProjectSettings | 5 sprites (`Bar.png` 52×9, `BlackBar.png` 58×10, `Heart.png` 13×12, `WhiteBar.png` 58×10, `health bar fill.png` 58×10 — all NPOT) | **GitHub: `Brackeys/Health-Bar`** tutorial repository | **All Rights Reserved (No LICENSE file in upstream repo)** | **Do Not Redistribute** | `README.md` links to Brackeys YouTube channel; upstream GitHub repo has no `LICENSE` file, meaning default copyright applies. `WhiteBar.png` and `health bar fill.png` used in `Game.unity`. |
| `nachos_rumble/Assets/OtherAssets/2DAssets/Icons/Light Theme/Light theme spritesheet 1.png` & `2.png` | UI Icon Spritesheets | PNG | 4096×4096 RGBA/Indexed (POT; imported with `maxTextureSize: 1024`) | **Unknown Third-Party Icon Pack** (Adobe XMP metadata in spritesheet 1; weapon/UI icon sheet) | No license or author attribution | **Unknown — Treat as Do Not Redistribute** | `Light theme spritesheet 2.png` is referenced in `PlayerController.prefab` (weapon/sniper icons). Origin and commercial/redistribution license are undocumented. |
| `nachos_rumble/Assets/OtherAssets/2DAssets/Icons/FallICon.png` | Kill Feed Fall Icon | PNG | 512×512 RGBA (POT), 29.8 KB | **Unknown** (likely web icon / Flaticon / custom) | No license metadata | **Unknown — Treat as Do Not Redistribute** | No text chunks or license file; used conceptually for fall-death kill feed entries. |
| `nachos_rumble/Assets/OtherAssets/2DAssets/SniperScope.png` | Sniper Scope Overlay | PNG | 1920×1080 RGBA (NPOT), 310 KB | **Unknown** (likely web graphic or custom) | No license metadata | **Unknown — Treat as Do Not Redistribute** | Referenced in `PlayerController.prefab`; trivial to recreate cleanly as a procedural/SVG asset. |
| `nachos_rumble/Assets/OtherAssets/2DAssets/Game Logo.png`, `LogoFULL.png`, `LSLogo.png`, `NachosCursor.png`, `Pixel tacos.png`, `Rounded40px@4x.png`, `crosshair.png` | Branding, Cursor & UI Sprites | PNG | `Game Logo.png`: 5000×5000 (7.8 MB, NPOT); `LogoFULL.png` & `LSLogo.png`: 1920×1080 (NPOT); `NachosCursor.png`: 128×128 (POT); `Pixel tacos.png`: 196×160 (NPOT); `Rounded40px@4x.png`: 320×320 (NPOT); `crosshair.png`: 16×16 (POT) | **Likely Student-Created Branding / Unverified UI Assets** | No explicit license or contributor sign-off in repo | **Unknown — Treat as Do Not Redistribute** (until author confirmation) | `LSLogo.png` ("Los Successos") and `Game Logo.png` / `LogoFULL.png` appear to be original team logos, while `Pixel tacos.png` and `Rounded40px@4x.png` have unknown origin. Requires teammate permission before publishing. |
| `nachos_rumble/Assets/OtherAssets/TextMesh Pro/Fonts/Tommy/TOMMY *_PERSONAL USE.otf` (5 weights) | UI Display Font | OTF | 79 KB–101 KB each (Light, Regular, Medium, Bold, Black) | **MadeType — "MADE TOMMY"** (DaFont) | **Personal Use ONLY** (`Copyright (c) 2020 by MadeType. All rights reserved.`) | **Do Not Redistribute** | Filename literally states `PERSONAL USE`; OpenType `name` table explicitly states `Free for personal use ONLY`. |
| `nachos_rumble/Assets/OtherAssets/TextMesh Pro/Fonts/Goma.ttf` | UI Display Font | TTF | 38.7 KB | **Goma Shin — "Gogono Cocoa Mochi"** | Proprietary freeware font (unverified redistribution rights) | **Unknown — Treat as Do Not Redistribute** | TTF `name` table identifies copyright `Goma Shin`, family `Gogono Cocoa Mochi`. Replace with Google Fonts OFL font. |
| `nachos_rumble/Assets/OtherAssets/TextMesh Pro/Fonts/LiberationSans.ttf` & TMP Essentials | Unity TextMesh Pro Built-in Font/Resources | TTF / Shaders | 350 KB (`LiberationSans.ttf` + `OFL.txt`) | **Unity TextMesh Pro / Red Hat Liberation Fonts** | SIL Open Font License 1.1 (`LiberationSans`) / Unity Companion License (TMP) | **Redistributable** (via Unity Package Manager, not vendored from old repo) | `LiberationSans - OFL.txt` present. In Unity 6, TextMesh Pro is built into `com.unity.ugui`—do not copy legacy 2020 TMP files. |

### 3.4 Audio & SFX

| Asset Path (relative to `projetS2`) | Category | Format | Size / Specs | Identified Origin / Provenance | License Status | Public-Repo Redistributability | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `nachos_rumble/Assets/Audio/ak47-1.wav`, `ak47-2.wav`, `deagle-1.wav`, `elite_fire.wav`, `scout_fire-1.wav` | Weapon Gunshot SFX (5 files) | WAV | `ak47-1/2`, `deagle-1`, `elite_fire`: 1ch, **8-bit, 22,050 Hz**, 1.18–1.43s (26–32 KB); `scout_fire-1`: 1ch, 16-bit, 22,050 Hz, 3.21s (141 KB) | **Valve — Counter-Strike 1.6 (GoldSrc)** game audio rips | **Copyrighted Commercial Game Audio (Valve Corporation)** | **Do Not Redistribute** | Exact canonical CS 1.6 filenames (`ak47-1.wav`, `ak47-2.wav`, `deagle-1.wav`, `elite_fire.wav`, `scout_fire-1.wav`) and GoldSrc engine audio format (mono 8-bit 22,050 Hz WAV). |
| `nachos_rumble/Assets/Audio/Minecraft-death-sound.mp3` | Player Death SFX | MP3 | 10 KB | **Mojang / Microsoft — Minecraft** classic player damage/death sound | **Copyrighted Commercial Game Audio (Mojang / Microsoft)** | **Do Not Redistribute** | Filename explicitly identifies Minecraft death sound; wired into `PlayerController.prefab` & `Game.unity`. |
| `nachos_rumble/Assets/Audio/SpawnSound.mp3` | Player Spawn SFX | MP3 | 8.9 KB | **YouTube DASH Rip** (source video unknown) | **Unknown / Likely Copyrighted** | **Do Not Redistribute** | ID3v2 header contains `Software: Lavf58.45.100`, `major_brand: dash` (signature of FFmpeg audio extraction from a YouTube DASH stream). |
| `nachos_rumble/Assets/Audio/Mexican_musique_WIP (1).mp3` | Main Menu Music | MP3 | 4.82 MB | **Likely Original Student WIP Track** (FL Studio 20, 2022) | No license or composer release in repo | **Unknown — Treat as Do Not Redistribute** (until composer confirms rights) | ID3v2 header contains `TYER: 2022`, `TENC: LAME in FL Studio 20`. If composed by Paul or a consenting teammate with no unlicensed samples, it could be cleared; otherwise replace with clean CC0/original music. |

### 3.5 Networking & Middleware

| Asset Path (relative to `projetS2`) | Category | Format | Size / Specs | Identified Origin / Provenance | License Status | Public-Repo Redistributability | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `nachos_rumble/Assets/Photon/` (134 files: PUN 2 v2.40, PhotonRealtime, PhotonChat, PhotonLibs, WebSocket) | Networking SDK | C# / DLL / PDF | PUN 2 v2.40 (2021-11-22) | **Exit Games — Photon Unity Networking 2 (PUN 2 - FREE)** (Unity Asset Store #119922) | Standard Unity Asset Store EULA (prohibits redistributing Asset Store packages in public repos) | **Do Not Redistribute** | `changelog.txt` confirms Exit Games PUN 2 v2.40. Also outdated for Unity 6; Nachos Rumble 2 should use Unity Netcode for GameObjects (NGO) or another cleanly-managed UPM/open-source networking stack. |

---

## 4. Technical Quality Audit

### 4.1 Rigs, Bone Structure & Humanoid Compatibility
- **`Player.fbx` (Active Character):**
  - Uses a 41-bone Maya AdvancedSkeleton hierarchy (`Root_M`, `Spine1_M`, `Spine2_M`, `Chest_M`, `Neck_M`, `Head_M`, `Scapula_R/L`, `Shoulder_R/L`, `Elbow_R/L`, `Wrist_R/L`, `Hip_R/L`, `Knee_R/L`, `Ankle_R/L`, `Toes_R/L`, plus simplified 2-finger hands: Thumb + MiddleFinger only).
  - Configured in Unity as `animationType: 3` (Humanoid) with automatic avatar generation (`avatarSetup: 1`). Because it lacks Index/Ring/Pinky finger chains, weapon-grip hand poses are crude, though basic locomotion works.
  - Animations (`Idle`, `Walk *`, `Run *`) were retargeted via Mixamo onto this exact 41-bone skeleton and driven by a simple 2D `Blend Tree` (`X_Velocity`, `Z_Velocity`). There are **no jump, crouch, aim/upper-body mask, reload, or death animations**.
- **`xbot.fbx` (Unused):** 67-bone standard Mixamo `mixamorig:*` Humanoid rig, 49,112 triangles—massively over-tessellated compared to the 2,592-tri game style.

### 4.2 Polygon Counts & Mesh Hygiene
- **`Player.fbx`:** 1,368 vertices / **2,592 triangles** across 6 sub-meshes and 8 separate materials. Very lightweight geometry, but 8 materials on a single character causes unnecessary draw calls (should be 1 atlas/palette material in Nachos Rumble 2).
- **`Environment.fbx`:** **103,490 vertices / 143,943 triangles** across **184 sub-meshes** and **247 duplicated materials** (`House.001`–`House.068`, `M_House_Wall_Top.001`–`.024`, `Yellow_2.001`–`.009`, `Buritos.001`–`.006`). Baking the entire level into a single monolithic 4.2 MB FBX with 247 material slots prevents prefab instancing, GPU instancing, occlusion culling, modular level iteration, and clean collider authoring.
- **`3D Guns`:** 484 to 3,082 triangles per weapon—good low-poly budget, sharing one palette texture, though `Minigun` (3,082 tris) and `AK-47` (1,957 tris) have unmerged sub-meshes (5–9 parts per gun).
- **`Sombrero.fbx`:** 4,134 triangles for a single hat (heavier than the entire `Player.fbx` character at 2,592 tris!), unrigged, 5 separate materials.

### 4.3 Texture Dimensions, Power-of-Two (POT) & Compression Issues
- **Oversized UI Texture:** `OtherAssets/2DAssets/Game Logo.png` is **5000×5000 pixels (7.8 MB)**, NPOT, imported with legacy `textureType: 2` (GUI) and clamped at `maxTextureSize: 2048`—wasting repository storage without improving in-game quality.
- **NPOT Textures:** `3D Guns/Texture/colors.png` (572×428), `LogoFULL.png` (1920×1080), `LSLogo.png` (1920×1080), `SniperScope.png` (1920×1080), `Pixel tacos.png` (196×160), `Rounded40px@4x.png` (320×320), and all 5 Brackeys health bar sprites (`52×9`, `58×10`, `13×12`) are non-power-of-two, inhibiting block compression (BC7/DXT5/ASTC) unless packed into Sprite Atlases.
- **Wasteful Downscaling:** `Light theme spritesheet 1.png` and `2.png` are stored as 4096×4096 PNGs but imported at `maxTextureSize: 1024`, discarding 93.75% of source pixels while bloating git history.
- **Audio Quality:** Weapon WAVs are 8-bit 22,050 Hz mono (audible quantization noise/hiss typical of 1998 GoldSrc audio).

### 4.4 Shader & Render-Pipeline Compatibility with Unity 6 URP
`projetS2` targets **Unity 2020.3.23f1 Built-in Render Pipeline** (`m_CustomRenderPipeline: {fileID: 0}`):
- **60 Built-in `Standard` materials** and **14 legacy Built-in Particle/Mobile materials** will render magenta in Unity 6 URP without material conversion to `Universal Render Pipeline/Lit` or `Particles/Unlit`.
- **11 `WarFX` custom CG/Surface shaders** (`WFX_S *`) and **1 `Stylized/Sky` custom CG shader** are written for the Built-in Render Pipeline and lack URP `UniversalPipeline` tags, HLSL includes, and SRP Batcher `CBUFFER` declarations—they are **not compatible with Unity 6 URP** without full shader rewrites.
- **Legacy Post-Processing:** `Scenes/Game_Profiles/Post-Processing Volume Profile.asset` uses Post Processing Stack v2, which is obsolete in Unity 6 URP (replaced by URP's native Volume Framework).
- **Missing `Packages/` Folder:** `nachos_rumble/Packages/manifest.json` was never committed to `projetS2`, making builds non-reproducible across machines.

### 4.5 Naming, Organization & Repo Hygiene Issues
- **Committed IDE/Editor Junk:** `.idea/` folders (including `Assets/Scripts/.idea/`), `.vsconfig`, and a nested Unity project inside `Assets/OtherAssets/2DAssets/Health-Bar-master/Health Bar/ProjectSettings/` (creating duplicate `ProjectSettings` inside `Assets/`!).
- **Unused & Bloated Assets:** Entire `LowPoly Environment Pack` (with 3 demo scenes), entire `WarFX` (Desktop + Mobile + Demo scene + M4 demo gun), 8 unused guns + 21 unused ammo meshes from `3D Guns`, `xbot.fbx`, `Sombrero.fbx`, `Mustache.fbx`, and 34 baked `.exr` lightmaps (~30+ MB) are committed even though most are unused.
- **Inconsistent Naming & Typos:** `LightningSettings.lighting`, `FallICon.png`, `audiomenu.cs`, `Windowmanager.cs`, `New Material.mat`, `New Material 1.mat`, `Sniper.asset` having `itemName: Rifle`, mixed French/English naming (`Puits`, `GrosArbresamere`, `Mexican_musique_WIP (1).mp3`).

---

## 5. Owner decision and import evidence

Paul confirmed authorship of the three character assets on 2026-12-12. Keep the originals in the read-only project. The public project copies live under `game/Assets/Art/Characters/Original/`. The manifest records the source revision, both hashes, tooling and approval for each. This grants no general reuse license to others.

| Check | Result | Evidence |
| --- | --- | --- |
| Character preservation | Passed | `Player.fbx` matches the source SHA-256. Only four path properties per accessory changed in the FBX header. The node counts and all 3,068 decoded arrays matched across the three files. |
| Private paths | Passed | Removed the document URL, source URL, original filename path and project directory from both accessory headers. Scanned all three copies for user paths and emails. |
| Git LFS | Passed locally | A temporary Git index produced three canonical pointers matching the manifest hashes and sizes. No push occurred. |
| Unity import and appearance | Blocked | Generate fresh metadata on the Mac. Check materials, rig mapping and whether the separate accessories duplicate geometry on the player before assembling any variant. |
| Separate game models | Passed locally | At revision `1deba2fe31d279b771796d872cf95c039dd6b304`, `3D Guns/Meshes/Guns/` contains 11 FBXs and `Meshes/Ammunition/` contains 21. Three were equipped in the old game. Paul confirmed creating the 11 models in Blender. The source metadata names 3ds Max 2017 as exporter. Removed 103 absolute paths and compared 536 decoded arrays, all identical. Copies are in `game/Assets/Art/Items/Original/`. The 21 other meshes and external palette remain outside this import. |

Use original art or verified CC0 replacements where reuse remains unresolved. Create new animation clips for the original rig. Leave third-party audio, fonts, packages, palette textures and the old code in the private project.

---

## Sources

- Local read-only forensic inspection of `paul-ber/projetS2` (all `.fbx` binary headers/geometry/bone/material tables, `.png`/`.tga` headers & XMP chunks, `.wav`/`.mp3` audio headers & ID3v2 tags, `.ttf`/`.otf` OpenType `name` tables, `.meta` import settings, `.shader`/`.mat`/`.prefab`/`.unity` YAML references, `ProjectSettings/`, and `Assets/Scripts/`).
- [Unity Asset Store — LowPoly Environment Pack (k0rveen)](https://assetstore.unity.com/packages/3d/environments/landscapes/lowpoly-environment-pack-99479)
- [Unity Asset Store — Customizable skybox (KM Key Mouse)](https://marketplace.unity.com/packages/2d/textures-materials/sky/customizable-skybox-174576)
- [Jean Moreno — JMO Assets License FAQ (War FX)](https://jeanmoreno.com/unity/faq/)
- [Unity Asset Store — PUN 2 - FREE (Exit Games)](https://assetstore.unity.com/packages/tools/network/pun-2-free-119922)
- [Unity Asset Store EULA FAQ](https://assetstore.unity.com/browse/eula-faq)
- [Unity Asset Store Terms and EULA](https://unity.com/legal/as-terms)
- [Adobe HelpX — Mixamo FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html)
- [Adobe Community — Mixamo Licensing, Royalties, Ownership, EULA and TOS](https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400?lang=en)
- [Adobe — Mixamo Additional Terms](https://wwwimages2.adobe.com/content/dam/cc/en/legal/servicetou/Mixamo-Addl-Terms-en_US-20210623.pdf)
- [GitHub — Brackeys/Health-Bar Repository](https://github.com/Brackeys/Health-Bar)
- [GitHub Docs — Licensing a Repository (default copyright when no LICENSE is present)](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)
- [DaFont — MADE TOMMY Font (Free for Personal Use)](https://www.dafont.com/made-tommy.font)

## Assumptions

- Nachos Rumble 2 will be hosted in a **public repository** and built for **Unity 6 with URP**, requiring all committed assets to be legally redistributable in source/raw form.
- Assets without a verifiable license file or documented clean-room authorship are treated conservatively as `Unknown — Treat as Do Not Redistribute` to protect the public repository from copyright/EULA violations.
- This audit is a technical and provenance assessment, not formal legal counsel.

## Open Questions

- How well does a new shared palette reproduce the intended colors in URP?
- Are the logos and menu music original and cleared for publication? They remain excluded.

## Confidence

High for the file counts and character authorship based on direct inspection and Paul’s confirmation. Owner confirmation covers the 11 models. The export metadata alone cannot establish who created them.
