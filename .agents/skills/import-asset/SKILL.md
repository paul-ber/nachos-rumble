---
name: import-asset
description: Safely import a 3D model, texture, animation, audio file, or voice bark into the repo with mandatory license, EU validity, public-repo redistribution, Git LFS, Unity AssetPostprocessor, and manifest verification.
---

# Skill: import-asset

Use this skill whenever adding or updating any binary asset under `game/Assets/` or `assets-src/`.

## Mandatory Checklist

1. **License & Cost Gate (before downloading or committing):**
   - Cost is €0 permanently (no paid licenses, no metered/converting trials).
   - Confirm exact license allows commercial use (`commercial_use: true`).
   - Confirm no EU territorial exclusion (`eu_valid: true` — France; reject Hunyuan / HY-Motion etc.).
   - Confirm legal redistribution in a **public GitHub repo** (`redistributable_public_repo: true`). Reject Unity Asset Store packages and Mixamo files unless an approved ADR specifies a compliant workflow.
   - Record output owner and any attribution requirement.
   - If importing from `paul-ber/projetS2` or a new third-party source, confirm Paul's explicit approval first.
2. **LFS & Storage Hygiene:**
   - Verify extension is tracked by Git LFS in `.gitattributes`.
   - Keep heavy raw masters (`.blend` sculpts, uncompressed 4K source layers) in `assets-src/heavy-masters/` (gitignored) so LFS stays comfortably inside GitHub Free's 10 GiB limit.
3. **Unity Import:**
   - Place asset in the standard `game/Assets/Art/...` or `game/Assets/Audio/...` folder so `AssetImportEnforcer` (`AssetPostprocessor`) applies deterministic import settings.
   - Let Unity generate the `.meta` file; never hand-write GUIDs.
4. **Manifest & Verification:**
   - Add a complete entry to `assets/manifest.yaml` (path, source, tool_or_model, license, commercial_use, eu_valid, output_owner, attribution, redistributable_public_repo, prompt, date).
   - Run `./scripts/asset-hygiene` and confirm `PASS`.
