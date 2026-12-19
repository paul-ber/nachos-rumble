"""Locked configuration, palette, metrics, and UV atlas bounds for Map 3: El Barco Dorado."""

from __future__ import annotations

import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]

SKILLS_DIR = REPO_ROOT / ".agents" / "skills"
SKILL_SCRIPT_DIRS = [
    SKILLS_DIR / "scenario-blender-expert" / "scripts",
    SKILLS_DIR / "scenario-blender-hard-surface" / "scripts",
    SKILLS_DIR / "scenario-blender-texturing-shading" / "scripts",
    SKILLS_DIR / "scenario-blender-export" / "scripts",
]

GAME_ART_ROOT = REPO_ROOT / "game" / "Assets" / "Art" / "Maps" / "ElBarcoDorado"
TEXTURES_DIR = GAME_ART_ROOT / "Textures"
MESHES_DIR = GAME_ART_ROOT / "Meshes"
DATA_DIR = GAME_ART_ROOT / "Data"

MASTERS_DIR = REPO_ROOT / "assets-src" / "heavy-masters" / "el_barco_dorado"
MATERIALS_BLEND = MASTERS_DIR / "materials.blend"

ARTIFACTS_DIR = REPO_ROOT / "artifacts" / "el_barco_dorado"
RENDERS_DIR = ARTIFACTS_DIR / "renders"
REPORTS_DIR = ARTIFACTS_DIR / "reports"
PLACEMENT_JSON = SCRIPT_DIR / "placement.json"


def ensure_skill_paths() -> None:
    """Append local Blender skill script directories to sys.path."""
    for folder in SKILL_SCRIPT_DIRS:
        path_str = str(folder)
        if path_str not in sys.path:
            sys.path.append(path_str)


def ensure_output_dirs() -> None:
    """Create all gitignored and runtime output directories."""
    for folder in (
        TEXTURES_DIR,
        MESHES_DIR / "Props",
        MESHES_DIR / "Architecture",
        MESHES_DIR / "EngineRoom",
        MESHES_DIR / "Backdrop",
        DATA_DIR,
        MASTERS_DIR,
        RENDERS_DIR,
        REPORTS_DIR,
    ):
        folder.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Global Metric Constants (Blender Z-Up, 1 unit = 1 meter)
# ---------------------------------------------------------------------------
GRID_MODULE_M = 2.0
SNAP_INCREMENT_M = 0.5

HULL_LENGTH_M = 52.0       # X: -26.0 .. +26.0
HULL_BEAM_M = 20.0         # Y: -10.0 .. +10.0
WATERLINE_Z = -1.80
ENGINE_FLOOR_Z = -3.00
ENGINE_SOFFIT_Z = -0.30
MAIN_DECK_Z = 0.00
LEVEL2_DECK_Z = 3.00
LEVEL2_SOFFIT_Z = 2.70
BRIDGE_ROOF_Z = 6.00
WHEELHOUSE_CROWN_Z = 7.20
MAST_PEAK_Z = 10.50

PLAYER_HEIGHT_M = 1.80
PLAYER_EYE_Z = 1.65
PLAYER_DIAMETER_M = 0.70
WAIST_COVER_MIN_M = 1.05
WAIST_COVER_MAX_M = 1.15
HEADGLITCH_COVER_M = 1.40
MIN_HEADROOM_M = 2.35
MIN_DOORWAY_W_M = 1.80
MIN_DOORWAY_H_M = 2.30
MAX_STAIR_SLOPE_DEG = 36.0

UV_TEX_NAME = "UVMap"
UV_LIGHT_NAME = "UVMap_Light"
TILE_WORLD_SIZE_M = 4.0     # 1024 px / 4.0 m = 256 px/m
TRIM_ATLAS_RES = 2048       # 2048 px / 4.0 m = 512 px/m
TILE_TEX_RES = 1024
ATLAS_GUTTER_PX = 8
ATLAS_GUTTER_UV = ATLAS_GUTTER_PX / float(TRIM_ATLAS_RES)

# ---------------------------------------------------------------------------
# Shared Material Names (7 baked PBR sets)
# ---------------------------------------------------------------------------
MAT_TEAK = "MAT_TeakDeck_Planks"
MAT_STUCCO_CREAM = "MAT_Stucco_Cream"
MAT_STUCCO_TEAL = "MAT_Stucco_DustyTeal"
MAT_TERRACOTTA = "MAT_Terracotta_Plaster"
MAT_TIMBER = "MAT_Timber_Weathered"
MAT_METAL = "MAT_Metal_Industrial"
MAT_TRIM = "MAT_TrimAtlas_Barco"

TILEABLE_MATERIALS = (
    MAT_TEAK,
    MAT_STUCCO_CREAM,
    MAT_STUCCO_TEAL,
    MAT_TERRACOTTA,
    MAT_TIMBER,
    MAT_METAL,
)
ALL_MATERIALS = TILEABLE_MATERIALS + (MAT_TRIM,)


# ---------------------------------------------------------------------------
# Palette Helpers (sRGB hex -> linear float RGB)
# ---------------------------------------------------------------------------
def hex_to_srgb(hex_str: str) -> tuple[float, float, float]:
    h = hex_str.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
    )


def srgb_channel_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear(hex_str: str) -> tuple[float, float, float, float]:
    r, g, b = hex_to_srgb(hex_str)
    return (
        srgb_channel_to_linear(r),
        srgb_channel_to_linear(g),
        srgb_channel_to_linear(b),
        1.0,
    )


PALETTE = {
    # Teak deck
    "teak_base": "#B57242",
    "teak_dark": "#9A5A32",
    "teak_bleached": "#C98A56",
    "teak_caulk": "#4A3326",
    # Cream stucco
    "cream_base": "#E2CFAF",
    "cream_ochre": "#D1B68F",
    "cream_damp": "#B89872",
    # Dusty teal stucco
    "teal_base": "#4E8A87",
    "teal_shade": "#3B6D6D",
    "teal_fade": "#73A49C",
    "teal_chip": "#C9B290",
    # Terracotta plaster
    "terra_base": "#C6623B",
    "terra_shadow": "#A34A2B",
    "terra_sun": "#DA8254",
    "terra_dust": "#D9B78E",
    # Weathered timber
    "timber_base": "#8D5029",
    "timber_dark": "#68381C",
    "timber_edge": "#C07D44",
    # Industrial marine steel
    "metal_base": "#434D56",
    "metal_dust": "#5B656E",
    "metal_rust": "#7B5038",
    "metal_bare": "#C8CDD2",  # >= sRGB 180 bare steel reflectance after AO
    # Trim atlas accents
    "awning_red": "#B84B32",
    "awning_cream": "#E6D3B3",
    "chevron_cream": "#DEC5A0",
    "sunburst_gold": "#D98245",
    "lifering_cream": "#E4D8C3",
    "lifering_red": "#C24830",
    "glass_tint": "#273847",
    "lamp_amber": "#EDA848",   # sRGB max 237 <= 243, warm amber glow
    "copper_bare": "#D08858",  # sRGB max 208 >= 180 bare copper reflectance
    "copper_patina": "#4F7B6F",
    "hazard_ochre": "#C98A36",
    "hazard_slate": "#3E464D",
    "crate_base": "#C27636",
    "crate_groove": "#985424",
    "crate_edge": "#D69856",
    "iron_oxidized": "#4D4642",
    "iron_bare": "#C2C6CA",    # sRGB max 202 >= 180 bare forged iron rim
    "agave_root": "#526E55",
    "agave_mid": "#738D66",
    "agave_tip": "#B8B472",
    # Environment / lighting
    "water_coastal": "#1D6B82",
    "sun_color": "#FFD49B",
    "sky_zenith": "#3B557A",
    "sky_horizon": "#E6A96E",
    "sky_nadir": "#283A56",
    "haze_tint": "#E8B87E",
    "engine_lamp": "#FFB85C",
}

# ---------------------------------------------------------------------------
# Trim Atlas Cell UV Bounds: (u0, u1, v0, v1)
# ---------------------------------------------------------------------------
TRIM_CELLS = {
    "1A_awning_red_cream": (0.00, 0.50, 0.75, 1.00),
    "1B_canopy_tricolor": (0.50, 1.00, 0.75, 1.00),
    "1B_canopy_valance": (0.50, 1.00, 0.75, 0.79),
    "2A_triangle_band": (0.00, 1.00, 0.625, 0.75),
    "2B_chevron_band": (0.00, 1.00, 0.50, 0.625),
    "3A_sunburst": (0.00, 0.25, 0.25, 0.50),
    "3B_lifering": (0.25, 0.50, 0.375, 0.50),
    "3B_glass": (0.375, 0.50, 0.25, 0.375),
    "3B_lamp": (0.25, 0.375, 0.25, 0.375),
    "3C_copper": (0.50, 1.00, 0.33, 0.50),
    "3C_caution": (0.50, 1.00, 0.25, 0.33),
    "4A_crate_wood": (0.00, 0.50, 0.00, 0.25),
    "4B_iron_hoops": (0.50, 0.75, 0.00, 0.25),
    "4C_agave_foliage": (0.75, 1.00, 0.00, 0.25),
}


def trim_cell_inner(key: str, pad_px: int = ATLAS_GUTTER_PX) -> tuple[float, float, float, float]:
    """Return UV bounds inset by pad_px on each side to prevent mipmap bleed."""
    u0, u1, v0, v1 = TRIM_CELLS[key]
    pad = pad_px / float(TRIM_ATLAS_RES)
    return (u0 + pad, u1 - pad, v0 + pad, v1 - pad)


# ---------------------------------------------------------------------------
# Lighting & Gate Camera Definitions (Blender Z-Up)
# ---------------------------------------------------------------------------
LIGHTING_RIG = {
    "sun_azimuth_deg": 220.0,
    "sun_elevation_deg": 22.0,
    "sun_color": PALETTE["sun_color"],
    "sun_strength": 5.0,
    "sun_angle_deg": 1.5,
    "sky_zenith": PALETTE["sky_zenith"],
    "sky_horizon": PALETTE["sky_horizon"],
    "sky_nadir": PALETTE["sky_nadir"],
    "sky_strength": 1.25,
    "mist_start": 65.0,
    "mist_depth": 275.0,
    "haze_tint": PALETTE["haze_tint"],
}

GATE2_CAMERAS = [
    ("gate_02_cam01_map03_match", (-14.5, 8.0, 4.65), (18.0, -1.5, 3.5), 95.0, None, (1536, 1024)),
    ("gate_02_cam02_plan03_ortho", (0.0, 0.0, 45.0), (0.0, 0.0, 0.0), None, 56.0, (1024, 1024)),
    ("gate_02_cam03_spawn_a", (-23.0, 0.0, 1.65), (0.0, 0.0, 1.65), 95.0, None, (1280, 800)),
    ("gate_02_cam04_spawn_b", (22.5, 0.0, 1.65), (0.0, 0.0, 1.65), 95.0, None, (1280, 800)),
    ("gate_02_cam05_traversal", (-5.0, -4.0, 1.65), (10.0, -3.5, 1.5), 90.0, None, (1280, 800)),
]

GATE3_CAMERAS = [
    ("gate_03_cam01_map03_hero", (-14.5, 8.0, 4.65), (18.0, -1.5, 3.5), 95.0, None, (1536, 1024)),
    ("gate_03_cam02_reverse_aft", (14.5, -2.5, 4.65), (-16.5, 1.0, 2.0), 95.0, None, (1536, 1024)),
    ("gate_03_cam03_aerial_3quarter", (-34.0, -28.0, 24.0), (0.0, 0.0, 2.0), 75.0, None, (1536, 1024)),
    ("gate_03_cam04_plan_topdown", (0.0, 0.0, 45.0), (0.0, 0.0, 0.0), None, 56.0, (1024, 1024)),
    ("gate_03_cam05_engine_room", (-8.5, -1.2, -1.35), (6.0, 0.0, -1.5), 95.0, None, (1536, 1024)),
    ("gate_03_cam06_below_cutaway", (0.0, 0.0, -0.4), (0.0, 0.0, -3.0), None, 52.0, (1024, 1024)),
    ("gate_03_cam07_bridge_window", (18.5, 1.5, 4.65), (-10.0, 0.0, 1.0), 95.0, None, (1536, 1024)),
    ("gate_03_cam08_north_flank", (-10.0, 8.5, 4.65), (16.0, 8.5, 4.0), 95.0, None, (1536, 1024)),
]
