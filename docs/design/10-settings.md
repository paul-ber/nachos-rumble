# 10 · Graphics and controls

**Size M** · Rendering and input · [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md), [ADR-0010](../adr/0010-runtime-ui-toolkit.md)

## Player-experience goal

Change from a laptop to a high-refresh display without losing controls or accepting an unreadable screen.

## Approach and rejected alternatives

Offer Low, Balanced, High and Custom. Start Balanced at native scale with modest shadows, pooled effects and motion blur off. Separate shadow range, cascades, MSAA, ambient occlusion, texture quality, effects density, vertical FOV, camera shake, frame cap, VSync, mouse sensitivity, inversion, controller dead zones, hold or toggle, remapping, subtitles and mixer levels. Preview reversible changes live. Confirm resolution changes within 15 seconds or restore the previous state.

The [Unity 6.7 URP list](https://docs.unity.com/en-us/engine/6000.7/manual/cameras/urp/change-resolution-scale-urp/upscaling-introduction) describes Auto, bilinear, nearest, STP, FSR 1–4, DLSS 4 and MetalFX spatial and temporal. Test availability in the installed pipeline and device. Begin with native, Auto and supported [STP](https://docs.unity.com/en-us/engine/6000.7/manual/cameras/urp/change-resolution-scale-urp/stp-enable). Gate optional vendor integrations on approval, package availability, platform and image quality. Avoid a universal option list that offers unavailable modes.

## Data structures and tunables

Versioned SettingsProfile JSON stores independent display, input, audio and accessibility groups. Clamp values, migrate known versions and preserve a last-good copy. Save atomically on Apply, outside gameplay. Use Input System action IDs for rebinding. Conflicts offer swap or cancel.

## Network implications

All preferences are local. FOV and visual scaling have no effect on authoritative visibility, movement, events or hit tests. Zero network overhead.

## Performance budget

Reserve **0.04 ms** main-thread time per frame, **8 MiB** resident memory and **0 draw calls** during a match at 120 FPS. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Unity URP and Input System under the existing project terms. No added upscaler plug-in or service is included. Recheck vendor redistribution terms before introducing any optional package. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [CI] **[SET1](../backlog/SET1.md)** · Round-trip a profile, migrate an older schema and reject truncated JSON. Invalid numbers clamp safely and previous valid preferences survive.
- [local] **[SET2](../backlog/SET2.md)** · Test all three presets, unsupported upscaling fallback and the 15-second display rollback. Save a per-platform list of available filters and captures.
- [local] **[SET3](../backlog/SET3.md)** · Rebind a movement action, resolve a conflict, adjust FOV and audio, toggle hold behavior and restart. All choices persist and resetting one section preserves the others.

## Risks

Temporal filtering can ghost UI or silhouettes. Composite HUD at output resolution and test fast pans.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0001](../adr/0001-unity-version-and-ci-strategy.md), [ADR-0010](../adr/0010-runtime-ui-toolkit.md)

## Assumptions

Native resolution is always available.

## Open Questions

Which filters actually appear on the Mac and on Linux with the pinned project?

## Confidence

Moderate for settings persistence. Exact platform capabilities need an editor and standalone probe.
