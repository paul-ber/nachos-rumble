# 17 · Art and audio pipeline

**Size M** · Content production · [ADR-0007](../adr/0007-animation-pipeline.md), [ADR-0011](../adr/0011-content-generation-3d-and-2d.md), [ADR-0012](../adr/0012-content-generation-voice-and-sfx.md)

## Player-experience goal

Preserve the original fighter and art style while keeping every export reproducible.

## Approach and rejected alternatives

Retain 14 sanitized FBXs from the [asset audit](../research/old-project-audit.md). Inspect the six player submeshes before attaching optional accessories. The eleven item models reference an external palette. Create an original small palette and inspect UV assignments under plaza lighting. Build the remaining party shapes from original geometry. Avoid bulk import of the legacy project.

Use Blender background scripts for scale, origin, transforms, UV and topology review. Prepare Humanoid mapping and new clips, bake only necessary joints and inspect extreme poses. Export to a staging folder, compare vertex counts and silhouette captures with source, then use approved lower-case extensions under Art. Keep large masters outside LFS. Run the Unity postprocessor, let the editor generate metadata, and regenerate prefabs from catalog IDs.

For textures use original palettes or cleared CC0 sources. For SFX prefer procedural tools or individually verified CC0 material. Trim and normalize outside Unity, use mono spatial sources and preview the compressed result. Hold voice clips until the consent and listening checks in [dialogue](07-voice.md).

## Data structures and tunables

Each file records source, tool and version, license, EU and commercial status, owner, attribution, raw redistribution permission, prompt or N/A, date and approver in [the manifest](../../assets/manifest.yaml). For old imports record both SHA-256 values. Verify staged pointers and source approval before inclusion. Stop on any unknown dependency.

## Network implications

Bake stable IDs and include the content hash in the join check. Never synchronize source models or clip data over the network.

## Performance budget

The offline pipeline consumes **0.00 ms**, **0 MiB** and **0 draw calls** in the player. Runtime content is charged to its consuming system. Target zero steady-state managed allocations. See the [measurement protocol](15-performance.md) for scope and the 240 FPS goal.

## Licenses and free-tier terms

Owner art stays all rights reserved. Blender and offline editing tools stay outside builds. CC0 inputs still need source records. Keep the cumulative LFS target at 1.5 GiB with a 2 GiB project cap and check account usage before large additions. No generation service required. [Shared cost and license rules](../roadmap.md#cost-and-rights) apply.

## Acceptance criteria

- [local] **[ART1](../backlog/ART1.md)** · Compare all source and destination hashes to the manifest, inspect the avatar and accessories, record scale, material slots and missing references, and capture a turntable.
- [local] **[ART2](../backlog/ART2.md)** · Inspect all eleven imported meshes with original materials and create the additional party silhouettes. Twelve selected presentation pairs resolve without missing textures or duplicate IDs.
- [local] **[ART3](../backlog/ART3.md)** · Provide at least two audited variations per surface and one per mandatory UI event. Verify mono spatial playback, LFS pointers, notices and manifest coverage.
- [CI] **[ART4](../backlog/ART4.md)** · A wrong texture setting, absent approval on a legacy import and an invalid LFS pointer each fail their own fixture. Reimporting valid assets preserves GUIDs.

## Risks

Legacy texture paths can silently resolve to missing or incorrect materials. Inspect prefabs in both views and compare an unlit palette swatch.

## Sources

[Approved vision](../00-intent/vision.md) · [ADR-0007](../adr/0007-animation-pipeline.md), [ADR-0011](../adr/0011-content-generation-3d-and-2d.md), [ADR-0012](../adr/0012-content-generation-voice-and-sfx.md)

## Assumptions

Memory for the finished art is charged to its consumer.

## Open Questions

Which items need separate first-person art after the original models are inspected?

## Confidence

High for preserved source bytes. Appearance and rig fidelity remain unverified.
