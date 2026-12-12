# ADR-0010: Runtime UI and High-Refresh-Rate HUD with UI Toolkit

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

Nachos Rumble 2 is a fast-paced multiplayer shooter targeting 120–240 Hz desktop play (8.33 ms total frame budget at 120 FPS; 4.17 ms at 240 FPS) on Windows, macOS, and Linux using Unity 6.7 LTS (`6000.7.0f1`). The runtime UI encompasses both:
- **Hot-path in-game HUD:** Dynamic crosshair, hitmarkers, directional damage indicators, ammo/health bars, killfeed, minimap/compass, and world-space nameplates/objective markers.
- **Full-screen / overlay interfaces:** Main menu, lobby/server browser, settings, scoreboard, pause menu, and an in-game developer console.

Under the project's code-first Unity rules, UI assets should be clean, text-diffable, and easy for coding agents to author, review, and test without fragile scene/prefab YAML merge conflicts.

## Decision Criteria

1. **Permanent €0 cost & zero external licensing risk:** Built-in Unity UI stack, EU commercial safe, zero public-repo restrictions.
2. **Code-first & agent-friendliness:** Text-based markup/styles (UXML/USS) with clean git diffs and minimal scene/prefab YAML.
3. **120–240 Hz runtime performance:** Minimal main-thread CPU cost, zero per-frame GC allocations, and no per-frame layout dirtiness on HUD hot paths.
4. **Shooter UI feature completeness:** World-space markers, custom vector/shader rendering (crosshair, radar, blur/vignette), localization, accessibility, and keyboard/gamepad navigation.
5. **WebGL compatibility:** Must not block a future WebGL build.

## Options Evaluated

### 1. Unity UI Toolkit (Unity 6.7 LTS / `6000.7`)
- **License & Cost:** Built into Unity 6.7 LTS (€0 under Unity Personal).
- **EU Validity & Public-Repo Redistribution:** 100% compliant; all authored UI files are plain-text `.uxml`, `.uss`, and `.cs`.
- **Verified Unity 6.2–6.7 LTS Capabilities:**
  - **World-Space UI:** Added in Unity 6.2 (panels positioned, rotated, and scaled in 3D space) ([Unity 6.2 What's New](https://docs.unity.com/en-us/engine/6000.5/manual/whats-new/unity62), [Unity World-Space UI Guide](https://unity.com/resources/how-to-create-world-space-ui-toolkit)), and expanded in Unity 6.7 with in-scene UI authoring, Animation-window support, and Panel Renderer screen-space tracking and profiling ([Unity 6.7 What's New](https://docs.unity.com/en-us/engine/6000.7/manual/whats-new/unity67)).
  - **Filters, Gradients & Custom Shaders:** Unity 6.3 introduced USS filters (`blur`, `tint`, `opacity`, `grayscale`, `contrast`, `hue-rotate`, `invert`, `sepia`) and Shader Graph support for custom UI shaders ([Unity 6.3 Release Notes](https://unity.com/releases/editor/whats-new/6000.3.0f1)). Unity 6.7 adds gradients, `z-index`, and faster selector matching ([Unity 6.7 What's New](https://docs.unity.com/en-us/engine/6000.7/manual/whats-new/unity67), [State of UI Toolkit in Unity 6.7](https://discussions.unity.com/t/state-of-ui-toolkit-in-unity-6-7/1736756)).
  - **Custom Vector & Mesh Drawing:** `MeshGenerationContext` exposes `Painter2D` for crisp resolution-independent vector crosshairs, hitmarkers, and compass ticks, plus custom mesh APIs with jobified parallel tessellation ([Generate 2D Visual Content](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-ui-renderer/uie-generate-2d-visual-content), [Parallel Tessellation](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-ui-renderer/uie-parallel-tessellation)).
  - **Runtime Data Binding:** Available since Unity 2023.2 / Unity 6.0 for binding C# data sources to UI properties ([Unity 6 UI Toolkit What's New](https://docs.unity.com/en-us/engine/6000.3/manual/whats-new/unity6)).
  - **Performance & Memory Improvements:** Computed styles reside in unmanaged memory, zero-allocation text-update overloads are available, and Unity 6.7 adds UI Toolkit Profiler timings for style, layout, bindings, and Panel Renderer updates ([State of UI Toolkit in Unity 6.7](https://discussions.unity.com/t/state-of-ui-toolkit-in-unity-6-7/1736756), [Profile Your UI](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-test-ui/profile-ui)).
  - **Localization & Accessibility:** Unity 6.7 includes built-in Localization and Smart Strings with direct UI Toolkit binding ([Localize UI Toolkit](https://docs.unity.com/en-us/engine/6000.7/manual/localization/translations/localize-ui-toolkit)). Runtime screen-reader support (Narrator on Windows, VoiceOver on macOS, TalkBack on Android) is **experimental** in Unity 6.7 ([Unity 6.7 What's New](https://docs.unity.com/en-us/engine/6000.7/manual/whats-new/unity67)).
  - **Gamepad / Keyboard Navigation:** Supported via `NavigationMoveEvent`, `NavigationSubmitEvent`, and `NavigationCancelEvent` integrated with Unity's Input System and EventSystem ([Runtime UI Event System](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-support-for-runtime-ui/uie-render-runtime-ui/uie-runtime-event-system)). However, Unity's UI team explicitly cautions that input navigation still has rough edges and may require custom focus handling ([State of UI Toolkit in Unity 6.7](https://discussions.unity.com/t/state-of-ui-toolkit-in-unity-6-7/1736756)).
  - **Experimental Features to Avoid in Core Dependencies:** Grid layout, reusable UI components, curved UI, and runtime screen-reader support are marked experimental in 6.7 ([Unity 6.7 What's New](https://docs.unity.com/en-us/engine/6000.7/manual/whats-new/unity67)).
- **WebGL Impact:** Supported on WebGL 2.0. Unity 6.7 specifically fixed rendering failures on some OpenGL ES and WebGL 2.0 devices caused by UI shaders exceeding platform vertex-uniform limits ([State of UI Toolkit in Unity 6.7](https://discussions.unity.com/t/state-of-ui-toolkit-in-unity-6-7/1736756)).
- **Pros:**
  - Best-in-class agent-friendliness: declarative UXML/USS files produce clean git diffs and zero `.prefab` YAML sprawl.
  - Unified stack for both runtime UI and custom Editor tools.
  - Built-in vector drawing (`Painter2D`), filters, Shader Graph support, world-space panels, and localization in 6.7 LTS.
- **Cons:**
  - Naive per-frame layout mutations (e.g., changing `width`/`margin`/`flex` every frame) trigger expensive Yoga layout passes and geometry regeneration.
  - Gamepad focus edge cases require deliberate focus-management helpers in menus and scoreboard overlays.

### 2. uGUI (`com.unity.ugui`)
- **License & Cost:** Built into Unity (€0 under Unity Personal).
- **EU Validity & Public-Repo Redistribution:** 100% compliant.
- **WebGL Impact:** Mature WebGL support.
- **Pros:**
  - Battle-tested Canvas batching and mature gamepad navigation.
- **Cons:**
  - Severely agent-unfriendly: layouts, anchors, and component references live in dense `.prefab`/`.unity` YAML with brittle GUID/FileID structures.
  - Canvas rebuild spikes when dynamic HUD elements dirty a shared Canvas; lacks native CSS-like styling, USS filters, and `Painter2D` vector drawing.

### 3. Hybrid Stack (UI Toolkit for Menus + uGUI for In-Game HUD)
- **License & Cost:** Built into Unity (€0).
- **Pros:**
  - Avoids any UI Toolkit HUD pitfalls by falling back to uGUI for the HUD.
- **Cons:**
  - Doubles UI architecture, input/focus wiring, localization bindings, styling tokens, and cognitive load for coding agents—unnecessary now that Unity 6.7 LTS provides world-space UI, `Painter2D`, unmanaged computed styles, Shader Graph UI shaders, and Panel Renderer profiling.

## Comparison Table

| Option | Cost & License | Agent / Diff Ergonomics | World-Space & Shaders (Unity 6.7) | 144–240 Hz HUD Viability | WebGL Impact | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| UI Toolkit (Unity 6.7 LTS) | Built-in (€0) | Very High (UXML/USS) | Native (World-space, USS filters, Shader Graph, `Painter2D`) | High (with layout-discipline rules) | Supported (6.7 WebGL 2.0 fix) | **Recommended** |
| uGUI | Built-in (€0) | Low (opaque YAML) | Native (Canvas) | High (with Canvas splitting) | Supported | Rejected |
| Hybrid (UI Toolkit + uGUI) | Built-in (€0) | Medium (split stacks) | Both | High | Supported | Rejected |

## Recommendation

Standardize on **Unity UI Toolkit (Unity 6.7 LTS)** for **all** runtime UI—both the high-refresh-rate in-game HUD and full-screen menus/dev console—while enforcing strict hot-path performance rules and avoiding experimental 6.7 features on critical paths.

Mandatory 120–240 Hz HUD engineering rules:
1. **Zero per-frame layout dirtiness:** Position dynamic HUD elements (crosshair segments, hitmarkers, directional damage arcs, compass ticks, floating markers) with `position: absolute` and animate exclusively via `translate`, `scale`, `rotate`, and `opacity` (never `left`/`top`/`width`/`margin` per frame).
2. **Use `UsageHints` and texture atlasing:** Tag frequently transforming/fading HUD elements with `UsageHints.DynamicTransform` and `UsageHints.DynamicColor`, and pack HUD icons into sprite atlases to minimize batch breaks ([Runtime UI Performance Considerations](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-support-for-runtime-ui/uie-performance-consideration-runtime)).
3. **Custom vector HUD via `Painter2D`:** Draw dynamic crosshairs (spread expansion), hitmarkers, and compass/minimap overlays inside dedicated `generateVisualContent` callbacks using `Painter2D` / `MeshGenerationContext` rather than creating dozens of DOM `VisualElement` nodes.
4. **Zero-allocation HUD updates:** Update ammo, health, and timer labels only when integer/threshold values actually change, using pre-cached strings or Unity's zero-allocation text-update paths rather than per-frame string interpolation. Pool killfeed rows (fixed max visible entries, recycled `VisualElement`s).
5. **Selective data binding:** Use Unity's runtime data binding for menus, settings, lobby lists, and localized text; drive the 120–240 Hz combat HUD imperatively from the client presentation event bus so update frequency is explicitly controlled.
6. **Explicit focus navigation:** Implement a small `UiFocusManager` helper wrapping `NavigationMoveEvent` / `NavigationCancelEvent` to guarantee deterministic initial focus, focus restoration on modal close, and clean keyboard/gamepad/mouse switching.
7. **Target-hardware profiling:** Unity does not publish a universal 120/240 FPS guarantee for UI Toolkit; enforce a HUD CPU budget (< 0.5 ms main-thread UI time at 144 Hz) verified in the Unity 6.7 UI Toolkit Profiler on target hardware.

## Consequences & Risks

- **Positive:** Single, modern, text-based UI stack with clean git diffs; fast agent authoring of UXML/USS; native world-space UI, USS filters, Shader Graph support, and built-in localization in Unity 6.7 LTS; WebGL remains unblocked.
- **Risks & Mitigations:**
  - *Accidental layout thrashing or GC spikes at 144–240 Hz:* Mitigate via code review rules, `UsageHints`, pooled killfeed rows, and automated Profiler budget checks during vertical slices.
  - *Gamepad navigation quirks:* Mitigate early with `UiFocusManager` and explicit `focusable`/`tabIndex` rules in UXML; test keyboard-only and gamepad navigation in every menu PR.
  - *WebGL shader/uniform limits:* Keep custom Shader Graph UI shaders simple and avoid stacking heavy USS blur filters over full-screen HUD layers so WebGL 2.0 stays performant.
  - *Screen-reader accessibility is experimental in 6.7:* Set semantic labels/roles on standard controls now so accessibility improves automatically as Unity stabilizes the feature, without depending on experimental APIs for core gameplay.

## Sources

- [Unity 6.7 LTS "What's New" (UI Toolkit, Localization, Experimental Features)](https://docs.unity.com/en-us/engine/6000.7/manual/whats-new/unity67)
- [State of UI Toolkit in Unity 6.7 (Unity Staff Status Post)](https://discussions.unity.com/t/state-of-ui-toolkit-in-unity-6-7/1736756)
- [Unity 6.7 Runtime UI Performance Considerations](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-support-for-runtime-ui/uie-performance-consideration-runtime)
- [Unity 6.7 Profile Your UI](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-test-ui/profile-ui)
- [Unity 6.7 Generate 2D Visual Content (`MeshGenerationContext` / `Painter2D`)](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-ui-renderer/uie-generate-2d-visual-content)
- [Unity 6.7 Parallel Tessellation](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-ui-renderer/uie-parallel-tessellation)
- [Unity 6.7 Runtime UI Event System & Input Handling](https://docs.unity.com/en-us/engine/6000.7/manual/uitoolkits/uielements/uie-support-for-runtime-ui/uie-render-runtime-ui/uie-runtime-event-system)
- [Unity 6.7 Localize UI Created with UI Toolkit](https://docs.unity.com/en-us/engine/6000.7/manual/localization/translations/localize-ui-toolkit)
- [Unity 6.2 What's New (World-Space UI)](https://docs.unity.com/en-us/engine/6000.5/manual/whats-new/unity62)
- [Unity World-Space UI Toolkit Guide](https://unity.com/resources/how-to-create-world-space-ui-toolkit)
- [Unity 6.3 Release Notes (USS Filters & Shader Graph)](https://unity.com/releases/editor/whats-new/6000.3.0f1)
- [Unity 6.0 UI Toolkit What's New (Runtime Data Binding)](https://docs.unity.com/en-us/engine/6000.3/manual/whats-new/unity6)

## Assumptions

- UI Toolkit is used with Unity's new Input System (`com.unity.inputsystem`) for unified mouse/keyboard and gamepad navigation.
- World-space UI is limited to lightweight nameplates, ping/objective markers, and diegetic weapon/ammo displays (not high-count damage-number spam).

## Open Questions

- Should the minimap/radar render via a `Painter2D` vector overlay driven by simulation coordinates (preferred for crispness and zero RenderTexture cost) or an orthographic RenderTexture?
- What is the exact main-thread UI Toolkit frame time at 144 Hz on the target macOS Apple Silicon and reference Windows PC once the full combat HUD (crosshair + hitmarker + killfeed + world-space nameplates) is active?

## Confidence

**High (90%)** — Unity 6.2–6.7 LTS UI Toolkit features, WebGL 2.0 fixes, experimental flags, and performance guidance are directly verified from Unity's official 6000.7 documentation and staff status post as of December 12, 2026. Final 144–240 Hz frame-time budgets must still be confirmed via target-hardware profiling.
