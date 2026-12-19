# Local Third-Party Skills Manifest

These skills are installed locally inside `.agents/skills/` for this repository only.

| Skill(s) | Upstream Repository | License | Purpose |
| --- | --- | --- | --- |
| `fps-shooter`, `create-game-assets`, `level-design`, `camera-systems`, `game-feel`, `game-visuals` | `gamedev-skills/awesome-gamedev-agent-skills` | Apache-2.0 | Shooter combat math, FP/TP cameras, level blockout, game feel, visual polish, asset manifests |
| `scenario-unity-expert`, `scenario-unity-world-building`, `scenario-unity-rendering-lighting`, `scenario-unity-shaders`, `scenario-unity-gameplay`, `scenario-unity-animation`, `scenario-unity-ui`, `scenario-unity-performance` | `scenario-labs/skills` (`skills/game-engines/unity/`) | MIT | Local Unity 6 URP batchmode, world building, lighting/bakes, HLSL shaders, animation, UI Toolkit, performance |
| `scenario-blender-expert`, `scenario-blender-hard-surface`, `scenario-blender-texturing-shading`, `scenario-blender-export` | `scenario-labs/skills` (`skills/dcc/blender/`) | MIT | Headless Blender 5 geometry, hard-surface bevel stacks, layered PBR shading, Unity FBX/GLB export checks |
| `gamedev-art-direction`, `gamedev-lighting`, `gamedev-modular-kit` | `sekaikx/ForgeSkills` | Apache-2.0 | One-page measurable art bible, greyscale value checks, lighting rigs, modular architectural kits |
| `game-art-image-gen` | Repo-authored (inspired by structured plan-generate-evaluate image pipelines) | Project-local | Real-time 3D PBR concept prompting and Vision Gate quality rubric |

Note: SaaS-only skills from `scenario-labs/skills` (billed MCP generators) and unlicensed upstream scripts were deliberately excluded.
