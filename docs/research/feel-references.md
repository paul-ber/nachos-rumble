# Game Feel Engineering & Design References — Nachos Rumble 2

This document establishes concrete engineering targets, frame/millisecond budgets, mathematical models, and Unity 6 implementation patterns for **gun feel**, **movement feel (FPS & TPS)**, and **footstep/surface feedback** in Nachos Rumble 2.

All timing targets are expressed in milliseconds alongside frame equivalents at **60 fps** (16.67 ms/frame) and **120 fps** (8.33 ms/frame) so gameplay feel stays frame-rate independent and verifiable across automated playtests and human play sessions.

---

## 1. Gun Feel Anatomy

Great shooter feel emerges from tight alignment across six independent layers: **recoil**, **ADS transitions**, **authored + procedural animation**, **layered audio**, **hit confirmation**, and **camera work**. As Derek Mattson noted in Naughty Dog's GDC 2024 talk [*A Second Shot: Improving Ranged Combat in The Last of Us Part II*](https://gdcvault.com/play/1034314/A-Second-Shot-Improving-Ranged), weapon feel is the sum of firing rate, kick, camera shake, firing patterns, sound, and hit reactions—with target hit reactions carrying disproportionate weight in perceived impact ([GDC 2024 slides](https://media.gdcvault.com/gdc2024/Slides/GDC%2Bslide%2Bpresentations/Mattson_Derek_ASecondShot_Notes.pdf)).

### 1.1 Recoil Architecture

Never couple visual viewmodel recoil, camera aim displacement, and projectile spread into a single variable. Separate them into three deterministic systems driven from one weapon configuration asset:

1. **Camera Recoil (Aim Offset):** Rotates the player's pitch and yaw view axes. Drives skill expression and mouse-down compensation.
2. **Viewmodel Kick (Visual & Procedural):** Purely cosmetic local-space translation and rotation applied to the first-person weapon rig (and third-person upper-body additive impulse). Communicates caliber and mass without making the crosshair unusable.
3. **Ballistic Spread / Bloom (Accuracy Cone):** Governs actual raycast/projectile deviation from the aim vector.

#### Rotational vs. Positional Kick Separation

| Recoil Layer | Primary Axes | Typical Starting Range (Assault Rifle / SMG / Heavy) | Recovery Model |
| --- | --- | --- | --- |
| **Camera Pitch Kick** | `+X` (upward pitch) | `0.45°–0.85°` / `0.25°–0.50°` / `1.4°–2.8°` per shot | Critically/slightly underdamped spring (`ζ = 0.85–1.0`) |
| **Camera Yaw Kick** | `±Y` (horizontal sway) | `±0.15°–0.40°` / `±0.20°–0.55°` / `±0.25°–0.60°` per shot | Spring-damper with directional bias table |
| **Camera Roll Impulse** | `±Z` (micro-tilt) | `±0.10°–0.35°` per shot | Fast overdamped return (`80–120 ms`) |
| **Viewmodel Positional Kick** | `-Z` (back toward eye), `+Y` (muzzle rise) | `-1.5 to -4.0 cm` Z, `+0.3 to +1.0 cm` Y | Snappy spring (`ω₀ = 25–40 rad/s`, `ζ = 0.65–0.80`) |
| **Viewmodel Rotational Kick** | `-X` (muzzle pitch up), `±Z` (wrist twist) | `2.0°–6.0°` pitch, `±1.0°–2.5°` roll | Slightly underdamped spring (`ζ = 0.60–0.75`) for crisp settle |

#### Spring-Damper Recovery Curve (Unity 6)

Use an analytical or semi-implicit second-order spring-damper rather than `Mathf.Lerp(current, 0, k * dt)` (which is frame-rate sensitive unless written as `1 - exp(-k * dt)` and lacks overshoot/momentum):

```csharp
// Second-order damped harmonic oscillator (semi-implicit Euler, fixed or clamped dt)
// Stiffness k = omega0 * omega0, Damping c = 2 * zeta * omega0
Vector3 force = -stiffness * (current - target) - damping * velocity;
velocity += force * dt;
current += velocity * dt;
```

- **Target snap-in time:** `25–50 ms` (1.5–3 frames @ 60 fps; 3–6 frames @ 120 fps) to peak kick.
- **Target recovery time (single tap):** `140–240 ms` (8–14 frames @ 60 fps; 17–29 frames @ 120 fps) to return within 5% of neutral.
- **First-Shot Accuracy & Auto-Recovery:**
  - Grant **near-zero or zero initial spread** on the first grounded ADS shot so disciplined aiming is rewarded.
  - **Predictable vs. Random Split:** Use a **70–85% deterministic curve** (a per-shot `(pitch, yaw)` lookup table indexed by consecutive shot count) plus **15–30% bounded per-shot variance**. Reset the shot index progressively during trigger release using a decay rate (`4–8 shots/sec`), rather than an instant hard reset on release, to prevent macro-tapping exploits.
  - **Player Compensation Rule:** If the player pulls the mouse down to counteract camera pitch kick, subtract their downward input from the stored recoil return buffer so the camera does not snap below the target when they stop firing.

### 1.2 Aim Down Sights (ADS)

ADS must feel crisp, readable, and consistent across all optic magnifications.

#### Transition Timings & Curves

| Weapon Class | ADS-In Duration | 60 fps / 120 fps Frames | ADS-Out Duration | Recommended Curve |
| --- | --- | --- | --- | --- |
| **Pistol / SMG** | `130–180 ms` | 8–11 / 16–22 frames | `110–150 ms` | Fast ease-out (`1 - (1 - t)^3`) or critically damped spring |
| **Assault Rifle / Carbine** | `200–260 ms` | 12–16 / 24–31 frames | `170–220 ms` | Ease-out cubic with subtle settle overshoot (`≤ 2%`) |
| **LMG / Sniper / Heavy** | `320–450 ms` | 19–27 / 38–54 frames | `260–360 ms` | S-curve / spring with heavier rotational inertia |

- **FOV Zoom Interpolation:** Interpolate **vertical FOV** smoothly along the same normalized ADS alpha `t ∈ [0, 1]` (or slightly delayed by `15–25 ms` on high-magnification optics to avoid sudden tunnel vision). Typical hip-to-ADS vertical FOV targets (assuming `70°–75°` vertical / `~103°–108°` horizontal @ 16:9 hip):
  - Iron sights / 1x red dot: `1.15x–1.25x` focal zoom (`58°–64°` vFOV).
  - 2x–3x mid-range optic: `2.0x–3.0x` focal zoom (`26°–38°` vFOV).
- **Sensitivity Scaling (Focal-Length / Monitor Distance Matching):**
  - Linear FOV-ratio scaling (`adsSens = hipSens * (adsFov / hipFov)`) feels slightly too fast at high zoom because screen-space projection follows `tan(FOV / 2)`, not `FOV`.
  - Use **0% Monitor Distance (Focal-Length Scaling)** as the default formula, as detailed in [Kovaak's Focal Length Sensitivity Scaling guide](https://www.kovaak.com/sens-scaling/) and examined in the IEEE CoG 2022 study [*Mouse Sensitivity in First-person Targeting Tasks*](https://ieee-cog.org/2022/assets/papers/paper_64.pdf):

    $$\text{Sens}_{\text{ADS}} = \text{Sens}_{\text{Hip}} \times \frac{\tan(\text{vFOV}_{\text{ADS}} / 2)}{\tan(\text{vFOV}_{\text{Hip}} / 2)}$$

  - Expose an optional **ADS Sensitivity Multiplier** (`0.50–1.50`, default `1.0`) and a **Monitor Distance Coefficient** (`0%` crosshair-locked vs. `75%`/`100%` screen-edge matching) in player settings.
- **Optic / Iron-Sight Alignment:** Author an explicit `SightAnchor` transform on each weapon/optic prefab. Compute the target ADS local transform dynamically at runtime so `SightAnchor` aligns dead-center with the camera optical axis (`x = 0, y = 0, z = eyeRelief`), eliminating hand-tuned per-weapon offset drift.
- **Procedural Sway Damping:** Scale procedural idle sway, look-lag inertia, and walk bob by `Mathf.Lerp(1.0f, adsDampFactor, adsAlpha)` where `adsDampFactor = 0.15–0.30` for standard sights and `0.08–0.15` for precision optics.

### 1.3 Animation Timing & Procedural Layers

First-person weapon animation is a communication medium first and a realism simulation second. In Bungie's GDC 2015 talk [*The Art of First Person Animation for Destiny*](https://www.gdcvault.com/play/1022297/The-Art-of-First-Person), Blizzard's GDC 2017 talk [*The First Person Animation of Overwatch*](https://www.gdcvault.com/play/1024319/Animation-Bootcamp-The-First-Person), and Ryan Duffin's GDC 2013 talk [*Giving Purpose to First-Person Animation*](https://www.gdcvault.com/play/1017633/Animation-Bootcamp-Giving-Purpose-to), the consistent lesson is **readability, silhouette, and snappiness within strict gameplay budgets** (for instance, fitting an entire iconic revolver reload into ~45 frames at 30 fps / 1.5 s). Similarly, Infinity Ward's animation overhaul for *Call of Duty: Modern Warfare (2019)* emphasized strong weight differentiation, reload-while-ADS support, and distinct dry vs. tactical reload beats ([Activision Intel](https://blog.activision.com/cn/zh/call-of-duty/2019-07/Modern-Warfare-Initial-Intel-Detailing-Advancements-in-Animation-and-Authenticity); [Game Informer interview with Mark Grigsby](https://gameinformer.com/exclusive-video/2019/08/23/the-new-animations-of-call-of-duty-modern-warfare)).

#### Authored Clip Timing Rules ("Anticipation / Snap / Settle")

- **Fire Ignition Punch:** Hit peak recoil displacement within **1–2 frames @ 60 fps (`16–33 ms`)** (2–4 frames @ 120 fps). Never ease *into* a gunshot; ignition is explosive, and easing belongs entirely on the recovery settle.
- **Reload / Draw Silhouette Beats:**
  - **Anticipation (`60–100 ms`):** Subtle counter-movement or wrist cant before mag release or weapon draw.
  - **Snap (`50–90 ms`):** Fast, high-velocity travel to the key action pose (mag seat, bolt rack, slide release).
  - **Pose Hold + Micro-Overshoot (`60–120 ms`):** Brief crisp hold with a `1–2°` damped overshoot so the eye registers the mechanical lock before blending back to idle.
  - **Dry vs. Tactical Reload:** Tactical reload (round chambered) skips bolt/slide rack (`~25–35%` shorter) and preserves reload cadence variety.
  - **Functional Interrupt Point:** Grant ammo in gameplay logic at the exact frame the magazine seats (typically `65–75%` through the clip) so sprint/ADS canceling the final settle feels responsive rather than punishing.

#### Unity 6 Procedural Layering Architecture (Playables + Animation Rigging)

Use Unity's **Playables Graph** ([Unity Playables Graph docs](https://docs.unity3d.com/es/current/Manual/Playables-Graph.html)) combined with the **Animation Rigging** package (`RigBuilder`, `MultiPositionConstraint`, `MultiRotationConstraint`, `TwoBoneIKConstraint`, `DampedTransform`; [Animation Rigging Workflow](https://docs.unity.cn/Packages/com.unity.animation.rigging%401.2/manual/RiggingWorkflow.html)) to evaluate authored clips first and layer procedural motion on top in deterministic order:

1. **Base Layer (PlayableMixer):** Authored idle, fire, reload, draw, holster, inspect clips.
2. **Additive Recoil Impulse Layer:** Spring-damper positional/rotational kick from Section 1.1.
3. **Look Inertia / Weapon Lag:** Spring-lagged rotation and slight horizontal translation driven by clamped `mouseDelta` (`maxLagPos ≈ 1.5–2.5 cm`, `maxLagRot ≈ 3–6°`), damped during ADS.
4. **Locomotion Bob & Strafe Tilt:** Lissajous figure-8 translation (`x = A sin(φ)`, `y = B |cos(φ)|` or `B sin(2φ)`) driven by the **stride phase** (not wall-clock time), plus `1.5°–3.5°` roll tilt on lateral strafe.
5. **Jump / Land Kick:** Downward spring impulse on landing scaled by impact vertical speed (`-1.5 to -5.0 cm` Y, `+2° to +6°` pitch dip), with upward float lag during jump takeoff.
6. **Wall-Clipping Prevention:** Short forward spherecast (`radius ≈ 0.08 m`, `distance ≈ barrelLength`) from camera/chest; smoothly blends weapon backward (`-Z`) and rotates muzzle slightly up/inward (or switches to a compressed "low-ready" pose) when obstructed, plus optional depth-clear or FOV-matched viewmodel rendering to prevent near-plane clipping.
7. **Left-Hand IK Pass (Animation Rigging):** `TwoBoneIKConstraint` locks the off-hand to a `LeftHandGrip` transform on the weapon so procedural sway, recoil, and ADS never detach the support hand (weight smoothly drops to `0` during magazine swap frames via animation curve).

### 1.4 Sound Layering & Acoustic Feedback

Top-tier shooter audio—exemplified by DICE's [*Redefining the Sound of the Great War: Soundscape of Battlefield 1*](https://www.gdcvault.com/play/1024111/Redefining-the-Sound-of-the) (GDC 2017), Blizzard's [*Overwatch: Play by Sound*](https://www.gdcvault.com/play/1023317/Overwatch-The-Elusive-GoalPlay) (GDC 2016), and Embark's indoor/outdoor recording and spatial occlusion work on *THE FINALS* ([Meet the Makers: Audio](https://www.thefinals.wiki/wiki/Meet_The_Makers%CB%90_Audio); [Patch 12.00 spatial occlusion notes](https://www.reachthefinals.com/patchnotes/12-00))—treats every gunshot as a **composite of frequency-separated layers** rather than a single monolithic WAV.

#### Five-Layer Gunshot Composite

| Layer | Frequency Focus | Role & Timing | Variation / Modulation |
| --- | --- | --- | --- |
| **1. Mechanical Transient** | `2–8 kHz` | Bolt/trigger click, firing pin snap (`0–15 ms` attack) | Round-robin 4–6 clips, `±3%` pitch |
| **2. Punch / Body** | `150 Hz–2 kHz` | Core ballistic crack & weapon identity (`0–80 ms`) | Round-robin 6–8 clips, slight gain/pitch jitter (`±0.5 dB`, `±2%`) |
| **3. Sub / Bass Thump** | `40–120 Hz` | Chest weight on first-person shots (`10–120 ms`) | High-pass filtered out on distant third-person shots (`> 15 m`) |
| **4. Environment Tail / Reverb** | `200 Hz–6 kHz` | Slapback echo & room decay (`60–1500 ms`) | Crossfaded between **Indoor (tight, bright)** and **Outdoor (wide, rolling)** based on short upward/radial raycasts |
| **5. Foley / Shell Casings & Low-Ammo** | `3–10 kHz` | Ejected brass bounce (delayed `250–450 ms`, surface-matched) + low-ammo click | **Low-Ammo Cue:** Fade in a subtle dry metallic rattle/ping starting at the **final 25% of the magazine**, ramping pitch (`+1` to `+3` semitones) and gain (`-12 dB` to `-3 dB`) down to the last round (as used in *Overwatch* and *Splitgate*; [Hexany Audio interview](https://gamedev.net/tutorials/audio/music-and-sound-fx/interview-hexany-audio-discusses-creating-the-sound-effects-for-splitgate-arena-warfare-r5124)) |

#### Distance Attenuation & Filtering (Unity 6)

- **Near (`0–15 m`):** Full-spectrum body + mechanical transient + local sub.
- **Mid (`15–50 m`):** Roll off sub (`< 100 Hz`) and mechanical detail; preserve `800 Hz–4 kHz` crack for tactical readability.
- **Far (`50–150+ m`):** Apply an `AudioLowPassFilter` (cutoff sweeping from `22 kHz` down to `2.5–4.5 kHz` over distance) and swap/blend to a dedicated **distant crack + reflection** layer so faraway gunfights sound vast rather than merely quiet.
- **Dynamic Mix Priority:** Duck ambient beds by `3–6 dB` during local firing bursts and reserve a dedicated un-ducked bus for **hit confirmation**, **headshot dinks**, and **incoming threat cues** (following Overwatch's threat-priority mixing philosophy).

### 1.5 Hit Feedback & Confirmation

Vlambeer's Jan Willem Nijman demonstrated in [*The Art of Screenshake*](https://www.youtube.com/watch?v=AJdEqssNZ-U) (INDIGO Classes 2013) that even primitive projectiles feel exhilarating when paired with immediate visual, audio, and kinetic confirmation.

#### Hitmarker Specification

| Hit Type | Visual Shape & Color | Scale Pop | Total Duration | Audio Confirmation |
| --- | --- | --- | --- | --- |
| **Body Hit** | 4 diagonal ticks, crisp white (`#FFFFFF`) | `1.35x → 1.0x` over `50 ms` | `120–150 ms` (7–9 f @ 60; 14–18 f @ 120) | Short muted "thwack" (`800 Hz–2 kHz`, `35–55 ms`), pitch rises slightly with consecutive hits |
| **Armor / Shield Hit** | Slightly thicker ticks, cyan/blue (`#4CC9F0`) | `1.45x → 1.0x` over `55 ms` | `140–170 ms` | Metallic/crystalline crack (`2.5–5 kHz`) + break shatter on depletion |
| **Headshot / Crit** | Double-chevron or expanded ticks, gold/amber (`#FFB703`) | `1.60x → 1.05x` over `65 ms` | `180–220 ms` (11–13 f @ 60; 22–26 f @ 120) | Crisp high-Q metallic "dink" (`3.5–6 kHz`, `70–110 ms`) layered over body thwack |
| **Kill Confirmation** | Bold crimson (`#E63946`) + outer flash ring | `1.80x → 1.0x` over `80 ms` | `240–300 ms` (14–18 f @ 60; 29–36 f @ 120) | Distinct low-end thump + resonant chime/cash-register tail (`150–250 ms`), never masked by weapon fire |

#### World & HUD Feedback

- **Surface Impact VFX & Decals:** Pooled per-surface impact burst (sparks + ricochet whine on metal; dust puff + crater decal on concrete/stone; splinters on wood; sand/dirt plume on terrain). Keep decal alignment normal-oriented with random `0–360°` Z-rotation.
- **Tracers:** Spawn visible fast-moving tracer ribbons on every 1st–3rd shot (and every shot for heavy/sniper weapons). In first-person, visually originate the tracer from the **world muzzle** and converge smoothly onto the **camera ray hit point** within `15–25 m` so the player never sees shots firing out of their forehead.
- **Incoming Damage Feedback:**
  - **Directional Hit Indicator:** Screen-space arc pointing toward the attacker's world-space bearing (`duration: 600–900 ms`, fades smoothly).
  - **Damage Vignette:** Subtle peripheral red pulse (`alpha 0.15–0.35`, fast `40 ms` attack, `350 ms` decay) scaled by damage fraction.
  - **Damage Numbers (Optional / Toggleable):** World-space floating pop-ups with upward arc + quick scale-in (`40 ms`) and fade (`450–650 ms`), aggregating rapid shotgun/SMG ticks to avoid visual clutter.
- **Micro-Hitstop & Camera Punch in Multiplayer:**
  - **Never freeze simulation time (`Time.timeScale`)** in a multiplayer shooter—world hitstop desynchronizes client prediction and hurts movement responsiveness.
  - Instead, simulate the *feeling* of hitstop through **local-only micro-feedback**: a `1–2 frame` (`16–33 ms`) reticle/hitmarker freeze at peak scale, a `0.15°–0.35°` camera micro-punch on heavy shotgun/sniper hits, and an immediate target flinch/ragdoll impulse on the victim's client visual rig.

### 1.6 Camera Work & Motion-Sickness Safeguards

Implement Squirrel Eiserloh's **trauma-based camera shake** from GDC 2016 ([*Math for Game Programmers: Juicing Your Cameras With Math*](https://media.gdcvault.com/gdc2016/Presentations/Eiserloh_Squirrel_JuicingYourCameras.pdf)):

- Maintain a scalar `trauma ∈ [0, 1]`. Events add clamped trauma (`rifle shot: +0.08`, `heavy explosion: +0.65`, `hard landing: +0.25`).
- Decay `trauma` linearly over time (`trauma = Mathf.Max(0f, trauma - decayRate * dt)`, with `decayRate ≈ 1.2–2.0 / s`).
- Compute actual shake intensity nonlinearly: **`shake = trauma * trauma`** (quadratic) or **`trauma * trauma * trauma`** (cubic) so minor bumps stay subtle while major explosions feel seismic.
- Drive rotational shake (`maxYaw`, `maxPitch`, `maxRoll` in degrees) and minimal translational offset using **smooth 1D Perlin/Simplex noise** sampled at `(seed, time * frequency)` (`frequency ≈ 18–30 Hz`) rather than uncorrelated per-frame white noise.

#### Dynamic FOV Kicks & Roll

- **Sprint FOV Kick:** `+4° to +7°` vertical FOV, smoothly blended (`180–250 ms` ease-out).
- **Slide / Dash FOV Kick:** `+8° to +12°` vertical FOV peak, decaying as slide speed drops.
- **Firing / Explosion FOV Pulse:** Brief `-0.5° to -1.5°` (firing punch) or `+3° to +5°` (nearby blast) spring pulse (`80–160 ms`).
- **Strafe & Landing Roll:** Subtle `0.5°–1.5°` camera Z-roll into lateral movement and a `1.0°–2.5°` damped pitch dip on landing.

#### Accessibility & Motion-Sickness Controls

Always expose user-configurable sliders/toggles in settings (defaulting to balanced values):
- **Camera Shake Intensity:** `0%–100%` (at `0%`, convert explosion/hit trauma into subtle HUD vignette + audio only).
- **Head Bob & Strafe Roll:** `0%–100%` (with a `Reduced Motion` preset that sets bob/roll to `0%` and disables sprint/slide FOV kicks).
- **Center Reticle / Persistent Dot:** Optional static center dot to anchor visual focus during fast movement.

---

## 2. Movement Feel Anatomy (FPS & TPS)

Movement feel determines how responsive, weighty, and skill-expressive a shooter is before a single bullet is fired. Classic Quake/Source movement math ([Quake III `bg_pmove.c`](https://github.com/id-Software/Quake-III-Arena/blob/master/code/game/bg_pmove.c); [Valve Source SDK 2013 `gamemovement.cpp`](https://github.com/ValveSoftware/source-sdk-2013/blob/master/src/game/shared/gamemovement.cpp); [Quake Player Movement Document](https://github.com/myria666/qMovementDoc/blob/main/README.md)) and Respawn's evolution of it in *Titanfall* ([Game Developer interview](https://www.gamedeveloper.com/design/designer-interview-getting-i-titanfall-i-s-controls-just-right)) remain the gold standard because velocity updates are **continuous, predictable, and deterministic**.

### 2.1 Ground Acceleration, Friction & Stopping

In Quake/Source style `PM_Friction` + `PM_Accelerate`:
1. **Apply ground friction first:** Drop current horizontal speed by `control * friction * dt`, where `control = max(speed, stopSpeed)`. Raising `stopSpeed` prevents long slippery slides at low speed and makes stopping feel crisp.
2. **Apply directional acceleration:** Project current velocity onto `wishDir` (`currentSpeed = dot(vel, wishDir)`), compute `addSpeed = wishSpeed - currentSpeed`, and clamp added velocity to `accel * wishSpeed * dt`.

| Feel Archetype | Ground Max Speed | Ground Accel (`accel`) | Ground Friction (`friction`) | Time to Top Speed | Stop Time (Zero Input) | Counter-Strafe Stop Time |
| --- | --- | --- | --- | --- | --- | --- |
| **Tactical (CS / Valorant style)** | `5.0–5.8 m/s` | `5.5–7.5` | `5.2–6.5` | `180–240 ms` | `180–250 ms` | `60–90 ms` (4–5 f @ 60) |
| **Arcade / Arena (Nachos Rumble 2 baseline)** | `6.5–7.5 m/s` (walk) / `9.0–10.5 m/s` (sprint) | `10.0–14.0` | `7.5–10.0` | `90–140 ms` | `100–150 ms` | `40–70 ms` (2.5–4 f @ 60) |
| **High-Momentum (Titanfall / Apex style)** | `6.5–7.5 m/s` (walk) / `9.5–11.0 m/s` (sprint) | `8.0–11.0` | `4.5–6.0` | `120–170 ms` | `160–230 ms` | Preserves momentum into slides/jumps |

- **Design Tradeoff:** For Nachos Rumble 2's energetic multiplayer pacing, start with the **Arcade / Arena** profile: snappy `~110 ms` acceleration and crisp `~120 ms` stop so peeking feels responsive without requiring strict tactical counter-strafing, while preserving momentum when chaining into a **slide** or **jump**.

### 2.2 Jumping, Coyote Time, Jump Buffering & Air Control

- **Jump Arc:** Crisp shooters use higher gravity than real-world `9.81 m/s²` to avoid "floaty moon jumps." Target **`gravity = 22–28 m/s²`** with a `1.1–1.4 m` jump apex (`~450–550 ms` airtime). Optionally apply `1.15x–1.25x` gravity multiplier while falling (`vy < 0`) for a punchier descent.
- **Coyote Time & Jump Buffering** (popularized across action games and documented by *Celeste* creator Matt Thorson; [GameSpot summary](https://www.gamespot.com/articles/celeste-dev-explains-how-they-made-their-game-feel/1100-6474775/)):
  - **Coyote Time:** `80–110 ms` (5–7 frames @ 60 fps) after walking off a ledge. Appropriate for **arcade/arena shooters** to eliminate frustrating missed jumps; keep shorter (`40–60 ms`) or disabled if aiming for strict tactical realism.
  - **Jump Buffering:** `100–130 ms` (6–8 frames @ 60 fps) before touchdown. Always include in arcade shooters so bunny-hops and ledge chains feel reliable.
- **Air Control / Air Strafing:**
  - Use a separate `airAccel` (`2.0–4.0` for moderate air control, or Source-style high `airAccel` with low `airWishSpeedCap ≈ 0.8–1.2 m/s` to enable curved air-strafing without instant mid-air 180° reversals).
  - Cap maximum horizontal speed cleanly (e.g., soft drag above `1.35x` sprint speed) so air-strafing feels rewarding without breaking map sightlines or network hit registration.

### 2.3 Transitions: Sprint-to-Fire, Crouch & Slide

- **Sprint-to-Fire Delay:** `100–160 ms` (SMG/pistol) to `180–260 ms` (AR/heavy). Cancel sprint immediately on fire input and fire on the first frame the weapon reaches ready-threshold (or allow buffered hip-fire during the last `30–40 ms`).
- **Crouch Transition:** Capsule height interpolates over `120–160 ms`; camera eye-height follows with a smooth damped spring (`~140 ms`) so crouch-spamming feels controlled rather than jarring. Enforce an overhead spherecast before uncrouching.
- **Slide Transition (if enabled):** Triggered by crouching above `85%` sprint speed. Apply an initial burst (`+1.5 to +2.5 m/s`), drop ground friction to `1.2–2.0`, tilt camera roll `3°–5°` into the slide direction, and enforce a `600–900 ms` slide cooldown or speed threshold to prevent infinite flat-ground acceleration loops.

### 2.4 Step-Up, Slopes & Camera Height Smoothing

- **Step-Up (`stepOffset`):** `0.30–0.45 m` so curbs, stairs, and low debris never snag player momentum.
- **Slope Limit:** `45°–50°` walkable; project horizontal velocity onto the ground plane normal when descending small slopes (`< 35°`) so the player does not awkwardly "launch" off stair tops.
- **Camera Height Smoothing on Stairs:** Decouple the **visual camera root** from raw physics collider Y snaps. When the physics controller steps up abruptly (`Δy ∈ [0.05, 0.45 m]`), apply a negative visual Y offset equal to `-Δy` and decay it back to `0` using `Mathf.SmoothDamp` (`smoothTime = 45–75 ms`). This keeps stairs silky smooth without lagging jumps or drops.

### 2.5 First-Person vs. Third-Person Feel Parity

Because Nachos Rumble 2 supports **both first-person (FPS) and third-person (TPS)** cameras, feel parity and competitive fairness require deliberate engineering—a problem Naughty Dog explicitly highlighted as "camera vs. character perception" in [*A Second Shot*](https://gdcvault.com/play/1034314/A-Second-Shot-Improving-Ranged) and analyzed in Mark Haigh-Hutchinson's GDC 2005 [*Fundamentals of Real-Time Camera Design*](https://media.gdcvault.com/gdc05/slides/GD_Haigh-Hutchinson_FundamentalsReal-TimeCameraDesign2.pdf).

#### TPS Camera Framing & Shoulder Swap

- **Over-the-Shoulder Offset:** Typical hip offset `(±0.55 m X, +0.20 m Y, -2.4 to -3.0 m Z)` relative to character head/pivot; ADS pulls closer to `(±0.40 m X, +0.12 m Y, -1.2 to -1.6 m Z)` with narrowed FOV.
- **Shoulder Swap:** Dedicated input smoothly interpolates `X` offset (`+0.55 m ↔ -0.55 m`) over `160–220 ms` (ease-out) and optionally mirrors the third-person aiming stance.
- **Wall Collision:** Use a spherecast (`radius = 0.18–0.25 m`) from the character's head pivot to the desired camera position. Pull camera **inward immediately** on collision (`0–30 ms`) to prevent wall-clipping, and ease **outward slowly** (`180–260 ms`) when clear to avoid camera jitter in doorways.

#### Aiming Parallax (Camera Ray vs. Muzzle Ray)

As documented in [Game Developer's *The Guerrilla Guide to Game Code*](https://www.gamedeveloper.com/programming/the-guerrilla-guide-to-game-code), a third-person camera offset creates a geometric parallax mismatch between what the crosshair sees and what the character's barrel can actually clear:

1. Cast a **Camera Aim Ray** from the center of the screen to find the world-space `aimPoint` (clamped at a minimum convergence distance of `3.0–5.0 m` so close walls don't make the character aim backward).
2. Cast a **Muzzle Verification Ray** from the character's weapon muzzle toward `aimPoint`.
3. If the muzzle ray hits geometry **earlier** than `aimPoint` (meaning cover blocks the barrel even though the crosshair sees past it), display a **secondary world-projected "blocked barrel" reticle** (e.g., a muted `×` or circle at the actual obstruction point) so the player immediately understands why their shot will clip cover.
4. Keep **server-authoritative hit validation** consistent between FPS and TPS by firing projectiles/hitscans from a standardized **character eye/muzzle origin** directed toward the resolved `aimPoint`—never directly from a floating TPS camera positioned behind cover.

#### Corner-Peeking Fairness Mitigations

In mixed FPS/TPS lobbies, unconstrained TPS gives players a "free periscope" around corners:
- **Camera-Mode Match Rules:** Support mode-locked lobbies (FPS-only or TPS-only) as the cleanest competitive default, while allowing mixed-camera casual/custom lobbies.
- **Visibility-Aware Mitigation (if mixed lobbies are enabled):** Keep the TPS camera tighter during crouch/cover (`Z` pulled closer), prevent camera horizontal offset from exceeding the character's shoulder width by more than `~0.35 m`, and optionally apply a brief `100–150 ms` peek-exposure animation when stepping out to fire so TPS players cannot instantaneously shoot around corners without exposing their hitbox.

---

## 3. Footsteps & Surface Feedback

Footsteps are simultaneously a **proprioception cue** (confirming your own speed, weight, and surface) and a **tactical spatial signal** (communicating enemy position and movement state).

### 3.1 Cadence & Speed-Based Layering

Never drive footsteps with a fixed `InvokeRepeating` or wall-clock timer—fixed timers drift out of sync with variable movement speeds, slopes, and animation blends. Use one of two deterministic drivers:

1. **Distance-Accumulated Stride Phase (Recommended for First-Person & Mixed Cameras):**
   - Accumulate planar grounded travel distance `strideDist += horizontalSpeed * dt`.
   - Trigger a footstep each time `strideDist >= strideLength(speed)`, alternating left/right foot.
   - Typical `strideLength`: **Crouch `1.2–1.4 m`**, **Walk `1.7–2.0 m`**, **Sprint `2.2–2.6 m`**.
   - Feed the normalized `stridePhase = strideDist / strideLength` directly into the **procedural weapon bob** (Section 1.3) so audio footsteps and visual bob stay 100% phase-locked.
2. **Animation Foot-Plant Events (Recommended for Third-Person Remote Avatars):**
   - Author foot-plant curves/events on locomotion clips, gated by `animator.GetLayerWeight` and minimum movement speed (`> 0.35 m/s`) to avoid double-triggering during blend-tree transitions.

#### Movement-State Audio Matrix

| State | Relative Volume | Pitch / Filter | Layering & Acoustic Details |
| --- | --- | --- | --- |
| **Crouch-Walk** | `-12 to -9 dB` | Slight low-pass (`~4–6 kHz`), softer transient | Cloth rustle + subtle heel/toe roll; short audible radius (`6–10 m`) |
| **Walk** | `0 dB` (reference) | Neutral | Surface impact + subtle gear/cloth layer (`15–22 m` radius) |
| **Sprint** | `+3 to +5 dB` | Brighter transient, `+3–5%` pitch | Harder heel strike + audible gear/weapon rattle (`28–40 m` radius) |
| **Land (Soft, `vy < 5 m/s`)** | `+2 dB` | Slightly lower pitch | Dual-foot thud (`30–50 ms` offset between left/right) |
| **Land (Hard, `vy ≥ 5 m/s`)** | `+6 dB` | Heavy low-end thump (`60–150 Hz`) | Simultaneous impact + gear clatter + brief effort exhale + surface debris burst |
| **Slide / Scuff** | `+3 dB` | Pitch & gain modulated by live slide speed | Looping surface scrape/gravel/sand bed with fast attack (`40 ms`) and speed-driven fadeout |

### 3.2 Surface Detection (Unity 6)

Resolve the ground surface via a fast, zero-allocation lookup on each footstep/landing/impact event (caching the collider's surface ID when grounded on the same collider):

1. **Primary — `PhysicsMaterial` Lookup:** In Unity 6, query `hit.collider.sharedMaterial` (`UnityEngine.PhysicsMaterial`; [Unity 6 `PhysicsMaterial` docs](https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/physicsmaterial)) against a `Dictionary<PhysicsMaterial, SurfaceDefinition>` baked at startup.
2. **Secondary — Unity Terrain Splatmap (`TerrainData.GetAlphamaps`):** If `hit.collider` is a `TerrainCollider`, convert `hit.point` to normalized terrain coordinates `(u, v)`, sample the `1×1` alphamap cell, pick the dominant `TerrainLayer` index, and map it to a `SurfaceDefinition` (sand, snow, dirt, grass, rock).
3. **Fallback — Component Override / Tag:** Optional `SurfaceOverride` component on props/decals (e.g., thin puddles or metal grates over concrete), falling back to a default `Concrete/Default` profile.

### 3.3 Audio Variation & Anti-Repetition

Players immediately notice "machine-gunning" if the same footstep clip plays twice in a row.
- **Pool Size:** Minimum **6–8 distinct one-shots** per surface (ideally separate heel/toe or walk/sprint banks for primary surfaces).
- **Shuffle-Bag / Non-Repeating Round-Robin:** Maintain a shuffled index queue per surface bank; never allow the first clip of the next shuffle to match the last clip of the previous shuffle.
- **Micro-Randomization:** Apply `±4–6%` pitch jitter and `±1.5 dB` volume jitter per step.

### 3.4 Footprints & Surface Particles (URP Performance Tradeoffs)

| Approach | How It Works in Unity 6 URP | Pros | Cons | Recommendation |
| --- | --- | --- | --- | --- |
| **Pooled URP Decal Projectors** | Ring-buffered pool of `DecalProjector` components (left/right footprint atlas) aligned to ground normal + yaw, fading opacity over `8–15 s` | Works on arbitrary meshes & terrain; GPU-instanced when sharing one material/atlas ([Unity 6 URP Decal docs](https://docs.unity.com/en-us/engine/6000.0/manual/visual-effects/decals/renderer-feature-decal/decal); [Decal Projector reference](https://docs.unity.com/en-us/engine/6000.3/manual/visual-effects/decals/renderer-feature-decal/projector-reference)); low engineering complexity | Decals bypass SRP Batcher by design; flat visual projection without true silhouette depth | **Use as baseline** for sand, snow, dirt, and wet footprints (pool cap: `64–128` active decals, single instanced atlas material) |
| **Shader Height/Normal Deformation (RT Stamp)** | Top-down orthographic RenderTexture centered on player stamps footprint height/normal offsets into a terrain/snow shader | True geometric/parallax depth in deep snow or thick sand; handles thousands of prints at constant GPU cost | Requires custom terrain/ground shader support; RT resolution limits sharpness across large arenas; extra VRAM & pass overhead | **Optional Phase 2+ upgrade** for dedicated deep-snow or beach arenas, layered only on deformable terrain |

- **Surface Particles:** Trigger a tiny, pooled particle burst (`3–8` GPU-instanced quads/sprites) on sprint steps, slides, and hard landings—sand/dust puffs on dirt/sand, snow spray on snow, water droplets on puddles. Keep alpha overdraw minimal (`< 0.35 m` particle radius) so close-range gunfights stay visually clean.

### 3.5 Zero-Network-Replication Footsteps (Local-Only Derivation)

**Never replicate footstep audio, footprint decals, or surface particles over the network.**
- Each client already receives authoritative/interpolated transform and velocity state for all players (local predicted player + remote interpolated players).
- Derive footsteps, surface raycasts, footprint decal placement, and dust bursts **100% locally on each client** from each character's visual transform, grounded state, velocity, and animation phase.
- **Benefits:** Zero bandwidth cost, zero RPC jitter, automatic spatial accuracy for every listener, and client-side quality scaling (e.g., disabling distant remote footprints beyond `25 m` on lower-end hardware).

---

## 4. Actionable Parameter & Tuning Checklist for Nachos Rumble 2

To iterate on feel without recompiling code, separate **authored tuning data** from runtime logic and expose high-leverage knobs in a live development panel.

### 4.1 Data-Driven `ScriptableObject` Architecture

| Asset Type | Key Tunable Fields |
| --- | --- |
| **`WeaponFeelProfile` (SO)** | `cameraRecoilPattern[]`, `recoilRandomness`, `cameraSpringOmega`, `cameraSpringZeta`, `viewmodelKickPos`, `viewmodelKickRot`, `viewmodelSpringOmega`, `viewmodelSpringZeta`, `adsInDuration`, `adsOutDuration`, `adsFovZoom`, `adsSwayDamp`, `sprintToFireDelay`, `lowAmmoThreshold` (default `0.25`), `shotTrauma` |
| **`MovementFeelProfile` (SO)** | `walkSpeed`, `sprintSpeed`, `crouchSpeed`, `groundAccel`, `groundFriction`, `stopSpeed`, `gravity`, `fallGravityMultiplier`, `jumpHeight`, `coyoteTime`, `jumpBufferTime`, `airAccel`, `airSpeedCap`, `stepOffset`, `stairSmoothTime`, `slideBoost`, `slideFriction`, `slideCooldown` |
| **`CameraFeelProfile` (SO)** | `hipVerticalFov`, `sprintFovKick`, `slideFovKick`, `strafeRollMax`, `traumaDecayRate`, `traumaExponent` (`2` or `3`), `shakeFrequency`, `tpsHipOffset`, `tpsAdsOffset`, `shoulderSwapDuration`, `wallPullOutTime` |
| **`SurfaceDefinition` (SO)** | `surfaceId`, `physicsMaterials[]`, `terrainLayerNames[]`, `footstepWalkBank`, `footstepSprintBank`, `landHardBank`, `slideLoopClip`, `bulletImpactVfx`, `bulletDecalIndex`, `footprintDecalIndex`, `stepParticleVfx`, `supportsFootprints` |

### 4.2 In-Game Dev Tweak Panel (Runtime Live Tuning)

Expose a toggleable runtime overlay (editor & development builds only) that edits active `ScriptableObject` values live and supports **Save to Asset / Reset / Copy JSON Preset**:
- **Tab 1 — Weapon Feel:** Recoil spring `ω₀` / `ζ`, viewmodel vs. camera kick scale, ADS duration, focal-length sensitivity toggle, trauma per shot, low-ammo audio ramp preview.
- **Tab 2 — Movement & Camera:** Ground accel/friction, gravity, coyote/buffer windows, stair smoothing, TPS offset X/Y/Z, shoulder-swap speed, FPS/TPS instant toggle.
- **Tab 3 — Audio & Surfaces:** Footstep stride length, surface debug HUD (prints live detected `PhysicsMaterial` / `TerrainLayer`), decal pool count, hitmarker audio/visual test triggers (Body / Armor / Headshot / Kill).

### 4.3 Objective & Subjective Verification Protocol

Feel must be validated both **objectively** (automated agents and telemetry) and **subjectively** (human playtesters in a dedicated Firing Range / Movement Gym scene):

#### Objective Checks (Automated Tests & Telemetry)
- **Frame-Rate Independence:** Run deterministic input scripts (10-shot spray, ADS toggle, jump-coyote test, stair run) at locked `30`, `60`, and `120` fps; assert final recoil angle, ADS completion time, jump apex height, and horizontal stopping distance match within `±3%`.
- **Latency Budgets:** Verify fire-to-muzzle-flash, fire-to-first-recoil-frame, and hit-to-hitmarker-render all occur within **1–2 frames (`≤ 33 ms` @ 60 fps)**.
- **Zero-Network Footsteps:** Confirm zero network RPCs or replicated events are emitted during continuous sprinting, jumping, and sliding.
- **Parallax & Wall-Clip Verification:** Automated sweep test in TPS behind half-height and vertical cover confirming the blocked-barrel indicator appears whenever the muzzle ray diverges from the camera ray, and confirming weapon geometry never clips through walls in FPS.
- **Performance Guardrails:** Profile URP decal draw calls with `128` active footprints (confirming single-material GPU instancing) and verify zero per-footstep GC allocations in `Update`/`FixedUpdate`.

#### Subjective Playtest Rubric (Human Playtesters in Feel Gym)
- **Blind A/B Pass:** Compare two presets (e.g., `ζ = 0.65` vs. `ζ = 0.90` recoil recovery; `100 ms` vs. `150 ms` ground stop) in the Feel Gym without showing numbers, rating each 1–5 on *snappiness*, *weight*, *readability*, and *comfort*.
- **Audio-Only Check:** Playtest with HUD hidden—can the tester reliably tell (a) when their magazine drops below 25%, (b) whether they landed a body shot vs. headshot vs. kill, and (c) what surface an enemy is sprinting on?
- **FPS ↔ TPS Parity Check:** Alternate between FPS and TPS on the same obstacle course and target range; verify aim sensitivity, movement cadence, and hit confirmation feel equally crisp in both views.

---

## Sources

- **Squirrel Eiserloh (GDC 2016):** [*Math for Game Programmers: Juicing Your Cameras With Math*](https://media.gdcvault.com/gdc2016/Presentations/Eiserloh_Squirrel_JuicingYourCameras.pdf) — Trauma-based nonlinear camera shake (`trauma^2` / `trauma^3`), Perlin noise, translational vs. rotational shake.
- **Jan Willem Nijman / Vlambeer (INDIGO Classes 2013):** [*The Art of Screenshake*](https://www.youtube.com/watch?v=AJdEqssNZ-U) — Hit confirmation, kick, particles, and feedback stacking.
- **Derek Mattson / Naughty Dog (GDC 2024):** [*A Second Shot: Improving Ranged Combat in The Last of Us Part II*](https://gdcvault.com/play/1034314/A-Second-Shot-Improving-Ranged) ([slides](https://media.gdcvault.com/gdc2024/Slides/GDC%2Bslide%2Bpresentations/Mattson_Derek_ASecondShot_Notes.pdf)) — Weapon feel components, hit reactions, and TPS camera vs. character perception.
- **David Helsby / Bungie (GDC 2015):** [*The Art of First Person Animation for Destiny*](https://www.gdcvault.com/play/1022297/The-Art-of-First-Person) — Responsive first-person arms, weapon, and camera animation under gameplay constraints.
- **Blizzard Entertainment (GDC 2017):** [*Animation Bootcamp: The First Person Animation of 'Overwatch'*](https://www.gdcvault.com/play/1024319/Animation-Bootcamp-The-First-Person) — First-person animation timing, personality, and frame budgets.
- **Ryan Duffin (GDC 2013):** [*Animation Bootcamp: Giving Purpose to First-Person Animation*](https://www.gdcvault.com/play/1017633/Animation-Bootcamp-Giving-Purpose-to) — First-person hand/weapon animation principles.
- **Infinity Ward / Activision (2019):** [*Modern Warfare Initial Intel: Detailing Advancements in Animation and Authenticity*](https://blog.activision.com/cn/zh/call-of-duty/2019-07/Modern-Warfare-Initial-Intel-Detailing-Advancements-in-Animation-and-Authenticity) & [Game Informer interview with Mark Grigsby](https://gameinformer.com/exclusive-video/2019/08/23/the-new-animations-of-call-of-duty-modern-warfare) — Weapon weight, ADS reloads, and reload variation.
- **DICE / EA (GDC 2017):** [*Redefining the Sound of the Great War: Soundscape of 'Battlefield 1'*](https://www.gdcvault.com/play/1024111/Redefining-the-Sound-of-the) — Weapon recording, foley, mixing, and dynamic range.
- **Blizzard Entertainment (GDC 2016):** [*Overwatch — The Elusive Goal: Play by Sound*](https://www.gdcvault.com/play/1023317/Overwatch-The-Elusive-GoalPlay) — Gameplay-first audio prioritization and dynamic state cues.
- **Embark Studios (*THE FINALS*):** [Meet the Makers: Audio](https://www.thefinals.wiki/wiki/Meet_The_Makers%CB%90_Audio) & [Patch 12.00 Spatial Occlusion Notes](https://www.reachthefinals.com/patchnotes/12-00) — Indoor/outdoor weapon recording and spatial occlusion/attenuation.
- **Hexany Audio (*Splitgate*):** [Creating the Sound Effects for Splitgate: Arena Warfare](https://gamedev.net/tutorials/audio/music-and-sound-fx/interview-hexany-audio-discusses-creating-the-sound-effects-for-splitgate-arena-warfare-r5124) — Layered low-ammo mechanical rattle cue.
- **Kovaak & IEEE CoG 2022:** [*Focal Length Sensitivity Scaling*](https://www.kovaak.com/sens-scaling/) & [*Mouse Sensitivity in First-person Targeting Tasks*](https://ieee-cog.org/2022/assets/papers/paper_64.pdf) — `tan(FOV/2)` ADS sensitivity scaling and control-display gain.
- **id Software & Valve:** [Quake III Arena `bg_pmove.c`](https://github.com/id-Software/Quake-III-Arena/blob/master/code/game/bg_pmove.c), [Valve Source SDK 2013 `gamemovement.cpp`](https://github.com/ValveSoftware/source-sdk-2013/blob/master/src/game/shared/gamemovement.cpp), and [Quake Player Movement Document](https://github.com/myria666/qMovementDoc/blob/main/README.md) — `PM_Friction`, `PM_Accelerate`, and air-movement math.
- **Respawn Entertainment:** [*Designer Interview: Getting Titanfall's Controls Just Right*](https://www.gamedeveloper.com/design/designer-interview-getting-i-titanfall-i-s-controls-just-right) — Source air-strafing heritage, sliding, and momentum chaining.
- **Matt Thorson (*Celeste*):** [GameSpot coverage of coyote time & jump buffering](https://www.gamespot.com/articles/celeste-dev-explains-how-they-made-their-game-feel/1100-6474775/) — Input tolerance timers for responsive jumping.
- **Mark Haigh-Hutchinson (GDC 2005) & Game Developer:** [*Fundamentals of Real-Time Camera Design*](https://media.gdcvault.com/gdc05/slides/GD_Haigh-Hutchinson_FundamentalsReal-TimeCameraDesign2.pdf) & [*The Guerrilla Guide to Game Code*](https://www.gamedeveloper.com/programming/the-guerrilla-guide-to-game-code) — Over-the-shoulder TPS framing and camera-to-muzzle parallax.
- **Unity 6 Official Documentation:** [Animation Rigging Workflow](https://docs.unity.cn/Packages/com.unity.animation.rigging%401.2/manual/RiggingWorkflow.html), [Playables Graph](https://docs.unity3d.com/es/current/Manual/Playables-Graph.html), [URP Decal Renderer Feature & Performance](https://docs.unity.com/en-us/engine/6000.0/manual/visual-effects/decals/renderer-feature-decal/decal), [URP Decal Projector Reference](https://docs.unity.com/en-us/engine/6000.3/manual/visual-effects/decals/renderer-feature-decal/projector-reference), and [`UnityEngine.PhysicsMaterial`](https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/physicsmaterial).

## Assumptions

- Nachos Rumble 2 targets an **energetic arcade/arena shooter feel** (snappy acceleration, forgiving coyote time/jump buffering, crisp ADS and recoil recovery) rather than slow mil-sim inertia; all numeric ranges above use arcade/arena as the baseline while noting tactical alternatives.
- The project runs on **Unity 6 URP** with `UnityEngine.PhysicsMaterial`, Animation Rigging, Playables, and pooled URP Decal Projectors.
- Both **first-person and third-person cameras** share one authoritative character movement simulation and one unified `WeaponFeelProfile` / `MovementFeelProfile` data model so feel parity is preserved across views.
- Audio playback uses Unity's built-in Audio Mixer / `AudioSource` pooling (or a middleware layer like FMOD/Wwise if adopted in a later ADR); all layering and attenuation rules above translate cleanly to either backend.

## Open Questions

1. **Competitive Camera Policy:** Will default multiplayer lobbies lock everyone to FPS or TPS per mode, or allow free mid-match switching with anti-corner-peeking mitigations?
2. **Slide & Momentum Ceiling:** Should Nachos Rumble 2 include sprint-to-slide chaining (Apex/Titanfall style) or stick to crisp grounded strafing + standard jump/crouch?
3. **Hitscan vs. Fast Projectiles:** Will primary weapons be hitscan with visual tracers, or physical projectiles with travel time (which affects tracer convergence and lead feedback)?
4. **Audio Middleware Decision:** Will Nachos Rumble 2 stay on Unity's native audio stack (with custom pooling, `AudioLowPassFilter`, and mixer snapshots) or adopt FMOD/Wwise for dynamic indoor/outdoor convolution tails and pitch-ramping low-ammo layers?

## Confidence

- **High** on mathematical models, frame/ms timing budgets, recoil/ADS/camera architecture, Quake/Source movement physics, Unity 6 APIs (`PhysicsMaterial`, URP Decal Projector GPU instancing, Playables + Animation Rigging), and verified GDC/studio references.
- **Medium** on exact final numeric defaults for Nachos Rumble 2 (e.g., exact walk speed, ADS duration per weapon class, and slide friction), because those depend on final arena scale, time-to-kill (TTK), and human playtest calibration in the Feel Gym.
