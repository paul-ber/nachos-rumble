# ADR-0007: Runtime Animation Architecture & Zero-Cost Animation Sourcing Pipeline

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

Nachos Rumble 2 is an agent-built multiplayer first-person/third-person arena shooter on Unity 6.7 LTS (`6000.7.0f1`) developed on an Apple Silicon Mac in France (EU) with a permanent €0 budget and a public GitHub monorepo. A multiplayer shooter requires responsive, decoupled animation across two distinct rigs:

1. **First-person viewmodel (local player only):** Weapon idle, walk bob, sprint tilt, aim-down-sights (ADS), recoil kickback, reload, and equip/unequip transitions that feel crisp at high frame rates without clipping.
2. **Third-person world character (remote players and shadows):** Locomotion (idle, run, strafe, crouch, jump/fall), upper-body aim pitch/yaw, weapon-hold poses, reload/fire gestures, and hit/death reactions synchronized with network state.

Traditional Unity `AnimatorController` state machines (`.controller` YAML graphs) are fragile for coding agents to edit, create merge conflicts, and explode combinatorially when combining locomotion, upper-body weapon stances, and procedural aim/recoil. At the same time, animation sourcing for a public repository developed in the EU carries strict licensing traps: Adobe Mixamo forbids standalone asset redistribution, major academic motion-capture datasets (AMASS, Bandai Namco, LAFAN1) are non-commercial, and Tencent's HY-Motion 1.0 explicitly excludes the European Union.

## Decision Criteria

1. **Code-first & agent friendliness:** Animation blending, layering, and procedural offsets must be driven from C# and small data manifests rather than sprawling binary/YAML Animator state graphs.
2. **EU territorial & commercial validity:** Every tool, dataset, and model must legally permit commercial game development from France (EU). Models with EU territorial exclusions are automatically disqualified.
3. **Public-repository redistribution:** Any animation file committed to the public GitHub repository (`.fbx`, `.glb`, `.anim`, `.bvh`) must be legally redistributable to third parties under its license (preferring CC0, MIT, Apache-2.0, or CC BY 4.0 with attribution).
4. **Permanent €0 cost:** Zero subscriptions, zero paid motion-capture services, zero credit cards or converting trials.
5. **Apple Silicon Mac compatibility:** Local authoring, retargeting, and capture workflows must run natively on macOS Apple Silicon (CPU/MPS/MLX) without requiring an NVIDIA CUDA GPU.

## Options Evaluated

### 1. Runtime Animation Architecture (Unity 6.7 LTS)

| Option | Unity 6.7 LTS Status | Code-First / Agent Friendly | Procedural Layering (ADS, Recoil, IK) | Verdict |
| --- | --- | --- | --- | --- |
| **Playables API (`PlayableGraph` + `AnimationPlayableOutput`) + Animation Rigging (`com.unity.animation.rigging` `6.7.0`)** | Core engine API + core-locked package ([Playable API](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/playables/playable), [AnimationPlayableOutput](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/animations/animationplayableoutput), [Animation Rigging 6.7](https://docs.unity.com/en-us/engine/6000.7/manual/packages-list/packages-all/pack-core/com-unity-animation-rigging)) | **High** — pure C# graph topology, zero `.controller` YAML merge conflicts | **Native** — `AnimationLayerMixerPlayable` for upper/lower body split; `RigBuilder` + `TwoBoneIKConstraint` / `MultiAimConstraint` / custom `IAnimationJob` for recoil, sway, ADS, and foot/hand IK | **Recommended** |
| **AnimatorController (`.controller` state machine)** | Core engine API ([Mecanim 6.7](https://docs.unity.com/en-us/engine/6000.7/manual/animation-section/animation-mecanim)) | **Low** — opaque serialized state graphs, poor diffability | **Medium** — requires dummy states and brittle parameter wiring | Rejected as primary runtime graph |
| **Animancer (Third-party Playables wrapper)** | Asset Store plugin | High | High | Rejected — Pro features are paid (violates €0 policy); Unity's native Playables API is sufficient behind a thin internal wrapper |

### 2. Authored & Motion-Capture Animation Sources

| Source | Verified License (Dec 2026) | Commercial Use | EU Valid | Public-Repo Redistributable | Verdict |
| --- | --- | --- | --- | --- | --- |
| **Quaternius Universal Animation Library** | **CC0 1.0** ([Quaternius](https://quaternius.com/packs/universalanimationlibrary.html)) | Yes | Yes | **Yes** (no attribution required) | **Recommended** (primary base locomotion & actions) |
| **Kenney 3D / Character Packs** | **CC0 1.0** ([Kenney Support](https://kenney.nl/support)) | Yes | Yes | **Yes** (no attribution required) | **Recommended** (prototyping & stylized baselines) |
| **OpenGameArt (strictly CC0-filtered)** | **CC0 1.0** (per-asset verification required) | Yes | Yes | **Yes** (only verified CC0 items; reject CC-BY-SA/NC) | **Conditional** (audit every file in `THIRD_PARTY_NOTICES.md`) |
| **100STYLE Motion Dataset** | **CC BY 4.0** ([Zenodo Record 8127870](https://zenodo.org/records/8127870), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) | Yes | Yes | **Yes** (with required attribution & license notice) | **Recommended** (stylized locomotion variety) |
| **CMU Graphics Lab Mocap Database** | Custom permissive ("free for all uses", commercial products allowed, **no direct resale of data even in converted form**; citation requested) ([CMU Mocap](https://mocap.cs.cmu.edu/)) | Yes (in products) | Yes | **Caution** — redistributing raw/converted `.fbx`/`.bvh` clips in a public repo without resale restrictions is legally gray; prefer CC0/CC BY 4.0 first, or keep CMU clips strictly derived/baked inside authored game assets with attribution | **Secondary / Caution** |
| **Bandai Namco Research Motion Dataset** | **CC BY-NC 4.0** (datasets 1 & 2; only Blender viz script is MIT) ([GitHub](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset), [License](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-1/LICENSE)) | **No** | Yes | No (non-commercial) | **Rejected** |
| **Ubisoft LAFAN1** | **CC BY-NC-ND 4.0** ([Ubisoft GitHub](https://github.com/ubisoft/ubisoft-laforge-animation-dataset)) | **No** | Yes | **No** (non-commercial + no derivatives) | **Rejected** |
| **Adobe Mixamo** | [Mixamo Additional Terms](https://wwwimages2.adobe.com/content/dam/cc/en/legal/servicetou/Mixamo-Addl-Terms-en_US-20210623.pdf) incorporating [Adobe General Terms §3.6](https://www.adobe.com/legal/terms-2.html): Content Files may be distributed only in connection with an End Use, **never on a stand-alone basis** | Yes (in compiled game builds) | Yes | **No** — committing raw Mixamo `.fbx` files to a public GitHub repo distributes them on a standalone basis, violating Adobe's terms | **Strictly Excluded from Public Repo** |

### 3. Video-to-Mocap & Local Authoring Tools (Apple Silicon Mac)

| Tool | Verified License (Dec 2026) | Output Ownership | Apple Silicon Mac Support | Verdict |
| --- | --- | --- | --- | --- |
| **Blender `5.2 LTS` / `5.3` + Rigify + CLI (`--background --python`)** | **GPLv3** ([Blender Releases](https://www.blender.org/releases/), [Blender License FAQ](https://www.blender.org/about/license/)) | **100% user-owned** — Blender's GPL does not apply to `.blend`, `.fbx`, `.glb`, or animation outputs | **Native macOS `arm64`** (Metal + Apple Silicon) | **Recommended** (primary authoring, retargeting, cleanup, and scripted keyframing) |
| **FreeMoCap** | **GNU AGPLv3** ([FAQ](https://docs.freemocap.org/about/faq/), [LICENSE](https://github.com/freemocap/freemocap/blob/main/LICENSE)) | **User-owned outputs** — AGPLv3 covers the software itself; maintainers explicitly confirm recorded BVH/FBX motion data belongs to the user ([Export Docs](https://docs.freemocap.org/1.x/guides/export-formats/), [Issue #319](https://github.com/freemocap/freemocap/issues/319)) | **Native Apple Silicon (M1+)** ([System Requirements](https://docs.freemocap.org/reference/system-requirements/), [Install](https://docs.freemocap.org/start/install/)) | **Recommended** (custom webcam/phone mocap for reloads, emotes, gestures) |
| **Pose2Sim** | **BSD-3-Clause** ([GitHub](https://github.com/perfanalytics/pose2sim)) | User-owned, **except** the `Whole_body` pose model option is non-commercial due to its training dataset ([README](https://github.com/perfanalytics/pose2sim/blob/main/README.md)) | Python / macOS compatible (with commercial-safe pose backend such as Apache-2.0 [MediaPipe](https://github.com/google-ai-edge/mediapipe)) | **Backup** (only with commercial-safe pose model, never `Whole_body`) |

### 4. Open Text-to-Motion AI Models (Dec 2026 Audit)

"Open weights" does not mean open source or commercially usable. Most academic text-to-motion models publish MIT code while training their pretrained checkpoints on **HumanML3D**, which incorporates **AMASS** and relies on **SMPL**—both restricted to **non-commercial research** ([HumanML3D README](https://github.com/EricGuo5513/HumanML3D/blob/main/README.md), [AMASS License](https://amass.is.tue.mpg.de/license.html), [SMPL Model License](https://smpl.is.tue.mpg.de/modellicense.html)).

| Model | License & Data Lineage (Dec 2026) | Commercial Use | EU Valid | Apple Silicon / Free Cloud | Verdict |
| --- | --- | --- | --- | --- | --- |
| **Tencent HY-Motion 1.0** | Tencent Community License **explicitly excludes the European Union, United Kingdom, and South Korea** from its licensed Territory ([HY-Motion License.txt](https://github.com/Tencent-Hunyuan/HY-Motion-1.0/blob/master/License.txt), [Issue #49](https://github.com/Tencent-Hunyuan/HY-Motion-1.0/issues/49)) | N/A in EU | **NO (EU Excluded)** | N/A | **HARD REJECT** |
| **MDM (Human Motion Diffusion Model)** | MIT code ([GitHub](https://github.com/GuyTevet/motion-diffusion-model), [LICENSE](https://github.com/GuyTevet/motion-diffusion-model/blob/main/LICENSE)), but pretrained checkpoints rely on HumanML3D/AMASS/SMPL (non-commercial) | **No** (for AMASS/SMPL checkpoints) | Yes | PyTorch CPU/MPS (slow) | **Rejected** |
| **MoMask** | MIT code ([GitHub](https://github.com/EricGuo5513/momask-codes)), pretrained on HumanML3D/AMASS (non-commercial) | **No** (for AMASS checkpoints) | Yes | PyTorch / CUDA-focused | **Rejected** |
| **MotionGPT** | MIT code ([GitHub](https://github.com/OpenMotionLab/MotionGPT), [LICENSE](https://github.com/OpenMotionLab/MotionGPT/blob/main/LICENSE)), pretrained on HumanML3D/AMASS (non-commercial) | **No** (for AMASS checkpoints) | Yes | PyTorch / CUDA-focused | **Rejected** |
| **PartLock-CMU** | **Apache-2.0** code & weights ([Hugging Face](https://huggingface.co/Yakimask/PartLock-CMU)); trained on CMU data rather than AMASS | Yes (per model card; verify CMU resale boundary) | Yes | Lightweight PyTorch (CPU/MPS feasible) | **Experimental Only** (needs quality & cleanup test in Blender) |
| **SprongMotion-14M (2026)** | Tagged **Apache-2.0** for weights ([Hugging Face](https://huggingface.co/SegerEnd/SprongMotion-14M)), **but** card adds extra non-Apache use restrictions (no military/warfare/espionage) and notes stiff/glitchy outputs | Ambiguous (custom restriction overlay) | Yes | Lightweight 14M params | **Rejected** (license overlay + low quality) |

## Recommendation

1. **Runtime architecture — Code-first Playables + Animation Rigging:**
   - Build a thin C# `CharacterAnimationGraph` wrapper over Unity 6.7 LTS `PlayableGraph`, `AnimationPlayableOutput`, `AnimationMixerPlayable`, and `AnimationLayerMixerPlayable`, paired with `com.unity.animation.rigging` (`6.7.0`).
   - **Strictly separate the First-Person Viewmodel and Third-Person World Rig:**
     - *First-person viewmodel:* Drive 80%+ of motion procedurally in C# (spring-damper weapon recoil, camera-delta sway, ADS transform interpolation, walk/sprint sinusoidal bob, reload/equip keyframes) over minimal base clips. This keeps feel tight, tunable via `ScriptableObject` weapon data, and easy for coding agents to iterate on.
     - *Third-person world rig:* Use Unity Humanoid retargeting with a two-layer `AnimationLayerMixerPlayable` (lower-body locomotion blend tree + upper-body avatar mask for weapon hold, fire, and reload) plus `com.unity.animation.rigging` constraints (`MultiAimConstraint` for spine/head aim pitch, `TwoBoneIKConstraint` for off-hand weapon grip and uneven-terrain foot placement).
   - Keep zero gameplay logic in `.controller` state machines; animations are pure presentation driven by replicated gameplay state.

2. **Animation sourcing hierarchy (EU-valid, commercial-safe, public-repo redistributable):**
   - **Tier 1 (Primary base clips):** CC0 animation packs (**Quaternius Universal Animation Library** and **Kenney**) for core humanoid locomotion, jumps, crouches, and basic actions.
   - **Tier 2 (Stylized locomotion expansion):** **100STYLE** (CC BY 4.0) with mandatory attribution tracked in `THIRD_PARTY_NOTICES.md`.
   - **Tier 3 (Custom shooter actions — reloads, ADS, weapon inspect, emotes):** Author directly via **Blender `5.2 LTS` / `5.3` + Rigify** (interactive or scripted via `blender --background --python`) and capture custom human reference motion locally on Apple Silicon using **FreeMoCap** (AGPLv3 tool, user-owned BVH/FBX outputs), retargeted and cleaned in Blender before exporting lightweight `.glb`/`.fbx` clips.
   - **Tier 4 (Procedural runtime layers):** Recoil, sway, ADS, hit-flinch, aim-offset, and hand/foot IK computed at runtime via `com.unity.animation.rigging` and C# spring physics.

3. **Hard exclusions (enforced in `scripts/asset-hygiene` and PR review):**
   - **No Mixamo files in the repository:** Raw Mixamo FBX files must never be committed to the public GitHub repo (violates Adobe's no-standalone-distribution clause). Because the project is an open public monorepo where contributors and CI must build from git without private asset buckets, Mixamo is excluded entirely rather than split into a private side-channel.
   - **No Tencent HY-Motion 1.0:** Explicitly banned due to EU/UK/South Korea territorial exclusion.
   - **No AMASS / SMPL / Bandai Namco / LAFAN1 datasets or checkpoints:** Banned due to non-commercial licensing (`NC` / `NC-ND` / MPI non-commercial terms).

## Free-Tier Limits, Licenses & Quota Safeguards

| Tool / Source | License | Commercial Use | EU Valid | Public-Repo Redistributable | Free-Tier Limits & Safeguards |
| --- | --- | --- | --- | --- | --- |
| Unity Playables API & `com.unity.animation.rigging` `6.7.0` | Unity Software License (Personal) | Yes (<$200k USD/12mo revenue/funding) | Yes | N/A (UPM core package) | Included in Unity 6.7 LTS Personal; €0, no quota. |
| Quaternius Universal Animation Library | CC0 1.0 | Yes | Yes | Yes | Unlimited; €0; no attribution required (credited voluntarily in `THIRD_PARTY_NOTICES.md`). |
| Kenney Assets | CC0 1.0 | Yes | Yes | Yes | Unlimited; €0; no attribution required. |
| 100STYLE Dataset | CC BY 4.0 | Yes | Yes | Yes (with attribution) | Unlimited; €0; requires retaining attribution and CC BY 4.0 notice in `THIRD_PARTY_NOTICES.md`. |
| Blender `5.2 LTS` / `5.3` + Rigify | GPLv3 (tool) / User-owned (outputs) | Yes | Yes | Yes (exported clips/rigs) | Local Apple Silicon execution; €0, no quota; keep heavy `.blend` masters out of Git LFS where possible or compress cleanly. |
| FreeMoCap | AGPLv3 (tool) / User-owned (outputs) | Yes | Yes | Yes (exported BVH/FBX) | Local Apple Silicon execution; €0, no quota; never commit FreeMoCap source code into the game repo. |
| Hugging Face Spaces ZeroGPU (if testing PartLock-CMU) | Platform ToS + Apache-2.0 model | Yes | Yes | Yes (generated clips) | **(a) Limit:** **5 min/day** free GPU quota per authenticated account (resets 24h after first use; [ZeroGPU Docs](https://huggingface.co/docs/hub/main/spaces-zerogpu)); hard cap, no payment method. **(b) Quota tracking:** Check the HF Space GPU quota indicator before each batch and log any kept outputs in `assets/manifest.yaml`; agents must never run automated loops against ZeroGPU. **(c) Output/data terms:** Public Spaces may log/cache inputs and outputs on third-party infrastructure—never upload private or sensitive data; outputs from Apache-2.0 models remain user-owned. |

## Consequences & Risks

- **Positive:** 100% EU-legal, commercially cleared, and public-repo safe; zero `.controller` YAML merge conflicts; coding agents can author, test, and tune animation blending and procedural weapon feel directly in C#; runs completely offline on Apple Silicon at €0.
- **Risks & Mitigations:**
  - *No turnkey AAA text-to-motion generator:* Because HY-Motion excludes the EU and MDM/MoMask rely on non-commercial AMASS/SMPL, we cannot lean on AI text-to-motion for production clips. Mitigation: combine Quaternius CC0 + 100STYLE CC BY 4.0 + FreeMoCap local webcam capture + procedural `Animation Rigging` layers, which gives cleaner shooter feel anyway.
  - *Playables boilerplate:* Raw `PlayableGraph` requires careful lifecycle cleanup (`graph.Destroy()` in `OnDestroy`) and explicit weight normalization. Mitigation: encapsulate graph construction and crossfades in a small, unit-tested `AnimationGraphRunner` in `NachosRumble.Presentation.Animation`.
  - *Dedicated server & WebGL compatibility:* Headless dedicated servers do not need skinning or Playables evaluation (only logical animation timing/hitboxes). Guard visual animation rig evaluation behind client-only presentation components. Both Playables and `com.unity.animation.rigging` work in WebGL without blocking a future web target.

## Sources

- [Unity 6.7 LTS `Playable` Script Reference](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/playables/playable)
- [Unity 6.7 LTS `AnimationPlayableOutput` Script Reference](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/animations/animationplayableoutput)
- [Unity 6.7 LTS Mecanim Animation Manual](https://docs.unity.com/en-us/engine/6000.7/manual/animation-section/animation-mecanim)
- [Unity 6.7 LTS `com.unity.animation.rigging` Core Package Page](https://docs.unity.com/en-us/engine/6000.7/manual/packages-list/packages-all/pack-core/com-unity-animation-rigging)
- [Adobe Mixamo Additional Terms](https://wwwimages2.adobe.com/content/dam/cc/en/legal/servicetou/Mixamo-Addl-Terms-en_US-20210623.pdf)
- [Adobe General Terms of Use (§3.6 Content Files)](https://www.adobe.com/legal/terms-2.html)
- [Tencent HY-Motion 1.0 Community License (EU/UK/KR Exclusion)](https://github.com/Tencent-Hunyuan/HY-Motion-1.0/blob/master/License.txt)
- [Tencent HY-Motion 1.0 License Clarification Issue #49](https://github.com/Tencent-Hunyuan/HY-Motion-1.0/issues/49)
- [Quaternius Universal Animation Library (CC0)](https://quaternius.com/packs/universalanimationlibrary.html)
- [Kenney Support & CC0 License](https://kenney.nl/support)
- [100STYLE Motion Dataset on Zenodo (CC BY 4.0)](https://zenodo.org/records/8127870)
- [CMU Graphics Lab Motion Capture Database Terms](https://mocap.cs.cmu.edu/)
- [Bandai Namco Research Motion Dataset (CC BY-NC 4.0)](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset)
- [Ubisoft LAFAN1 Animation Dataset (CC BY-NC-ND 4.0)](https://github.com/ubisoft/ubisoft-laforge-animation-dataset)
- [FreeMoCap FAQ (AGPLv3)](https://docs.freemocap.org/about/faq/)
- [FreeMoCap GitHub LICENSE (AGPLv3)](https://github.com/freemocap/freemocap/blob/main/LICENSE)
- [FreeMoCap System Requirements (Apple Silicon M1+)](https://docs.freemocap.org/reference/system-requirements/)
- [FreeMoCap Export Formats (FBX/BVH)](https://docs.freemocap.org/1.x/guides/export-formats/)
- [FreeMoCap Output Ownership Discussion (Issue #319)](https://github.com/freemocap/freemocap/issues/319)
- [Pose2Sim Repository (BSD-3-Clause & Non-Commercial `Whole_body` Notice)](https://github.com/perfanalytics/pose2sim/blob/main/README.md)
- [Google MediaPipe (Apache-2.0)](https://github.com/google-ai-edge/mediapipe)
- [Blender Releases (`5.2 LTS` & `5.3`)](https://www.blender.org/releases/)
- [Blender License FAQ (User-Owned Outputs)](https://www.blender.org/about/license/)
- [HumanML3D Repository (AMASS Dependency)](https://github.com/EricGuo5513/HumanML3D/blob/main/README.md)
- [AMASS Dataset License (Non-Commercial)](https://amass.is.tue.mpg.de/license.html)
- [SMPL Model License (Non-Commercial)](https://smpl.is.tue.mpg.de/modellicense.html)
- [MDM Repository (MIT Code)](https://github.com/GuyTevet/motion-diffusion-model)
- [MoMask Repository (MIT Code)](https://github.com/EricGuo5513/momask-codes)
- [MotionGPT Repository (MIT Code)](https://github.com/OpenMotionLab/MotionGPT)
- [PartLock-CMU Model Card (Apache-2.0)](https://huggingface.co/Yakimask/PartLock-CMU)
- [SprongMotion-14M Model Card](https://huggingface.co/SegerEnd/SprongMotion-14M)
- [Hugging Face Spaces ZeroGPU Documentation](https://huggingface.co/docs/hub/main/spaces-zerogpu)

## Assumptions

- Characters share a consistent Unity Humanoid skeleton (matching Blender Rigify's game-friendly deform hierarchy) so CC0/CC BY 4.0 clips retarget cleanly across all player skins.
- Weapon viewmodels use a standardized bone naming convention (`root`, `weapon_pivot`, `magazine`, `bolt`, `muzzle`, `left_hand_ik`, `right_hand_ik`) so procedural recoil, ADS, and IK code works identically across weapons.
- Git LFS bandwidth (10 GiB/month on GitHub Free, per ADR-0001) is conserved by committing lean, keyframe-reduced `.glb`/`.fbx` clips rather than raw multi-camera FreeMoCap video recordings.

## Open Questions

- Should we keep `PartLock-CMU` (Apache-2.0) out of the pipeline entirely until a smoke test proves its retargeted quality beats simple Blender keyframing + FreeMoCap?
- For 100STYLE (CC BY 4.0), should we commit only the retargeted `.anim` / `.fbx` clips we actually use (with an automated `THIRD_PARTY_NOTICES.md` check in `scripts/asset-hygiene`) to avoid bloating Git LFS?

## Confidence

**High (90%)** — Unity 6.7 LTS Playables + `com.unity.animation.rigging` `6.7.0`, Mixamo's standalone redistribution ban, Tencent HY-Motion's EU exclusion, AMASS/SMPL's non-commercial restrictions, and FreeMoCap's Apple Silicon support and AGPLv3 terms are all verified from primary sources as of December 2026. Minor uncertainty remains only around whether any 2027 commercial-safe open text-to-motion model will surpass FreeMoCap + CC0 clips.
