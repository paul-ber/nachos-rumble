"""WP0: Shared procedural PBR materials, Cycles 29-map Unity URP baker, audit, and Gate 0 renders."""

from __future__ import annotations

import json
import math
import os
import struct
import sys
import tempfile
import zlib
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from config import (  # noqa: E402
    ALL_MATERIALS,
    ARTIFACTS_DIR,
    MAT_METAL,
    MAT_STUCCO_CREAM,
    MAT_STUCCO_TEAL,
    MAT_TEAK,
    MAT_TERRACOTTA,
    MAT_TIMBER,
    MAT_TRIM,
    MATERIALS_BLEND,
    PALETTE,
    RENDERS_DIR,
    REPORTS_DIR,
    TEXTURES_DIR,
    TILE_TEX_RES,
    TILEABLE_MATERIALS,
    TRIM_ATLAS_RES,
    TRIM_CELLS,
    UV_TEX_NAME,
    ensure_output_dirs,
    ensure_skill_paths,
    hex_to_linear,
)
from lib.export_utils import configure_cycles_device  # noqa: E402
from lib.lighting_rig import create_camera, setup_golden_hour_rig  # noqa: E402

ensure_skill_paths()
import bx_materials as M  # noqa: E402
import bx_review as R  # noqa: E402

BAKE_SAMPLES = 64
UV_CELL_NAME = "UVMap_Cell"


# ---------------------------------------------------------------------------
# Bit-Exact PNG Writer (Zero Blender Color-Management Drift on Linear Data)
# ---------------------------------------------------------------------------
def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def write_png(path: Path, arr_u8: np.ndarray) -> None:
    """Write an 8-bit Grayscale (H,W), RGB (H,W,3), or RGBA (H,W,4) PNG with row 0 at top."""
    if arr_u8.dtype != np.uint8:
        raise ValueError(f"Expected uint8 array, got {arr_u8.dtype}")
    if arr_u8.ndim == 2:
        h, w = arr_u8.shape
        color_type = 0
        rows = arr_u8
    elif arr_u8.ndim == 3 and arr_u8.shape[2] == 3:
        h, w, _ = arr_u8.shape
        color_type = 2
        rows = arr_u8.reshape(h, w * 3)
    elif arr_u8.ndim == 3 and arr_u8.shape[2] == 4:
        h, w, _ = arr_u8.shape
        color_type = 6
        rows = arr_u8.reshape(h, w * 4)
    else:
        raise ValueError(f"Unsupported PNG array shape: {arr_u8.shape}")

    raw = b"".join(b"\x00" + rows[y].tobytes() for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, color_type, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", zlib.compress(raw, level=6))
        + _png_chunk(b"IEND", b"")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def linear_to_srgb_u8(lin: np.ndarray) -> np.ndarray:
    x = np.clip(lin, 0.0, 1.0)
    srgb = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-12), 1.0 / 2.4) - 0.055)
    return np.clip(np.round(srgb * 255.0), 0, 255).astype(np.uint8)


def linear_to_u8(lin: np.ndarray) -> np.ndarray:
    return np.clip(np.round(np.clip(lin, 0.0, 1.0) * 255.0), 0, 255).astype(np.uint8)


def read_image_rgba(img: bpy.types.Image) -> np.ndarray:
    """Read bpy Image pixels as (H, W, 4) float32 flipped so row 0 is top (V=1)."""
    w, h = img.size
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    arr = buf.reshape((h, w, 4))
    return np.flipud(arr).copy()


# ---------------------------------------------------------------------------
# Shader Node Helpers (Blender 5.x Safe)
# ---------------------------------------------------------------------------
def _node(nt: bpy.types.NodeTree, idname: str, loc=(0, 0), label: str | None = None, **props):
    n = nt.nodes.new(idname)
    n.location = loc
    if label:
        n.label = label
    for k, v in props.items():
        setattr(n, k, v)
    return n


def _math(nt, op: str, a=None, b=None, loc=(0, 0), clamp=False):
    n = _node(nt, "ShaderNodeMath", loc, operation=op, use_clamp=clamp)
    for idx, val in ((0, a), (1, b)):
        if val is None:
            continue
        if isinstance(val, bpy.types.NodeSocket):
            nt.links.new(val, n.inputs[idx])
        else:
            n.inputs[idx].default_value = float(val)
    return n.outputs[0]


def _mix_color(nt, fac, col_a, col_b, loc=(0, 0), blend="MIX", clamp=True):
    n = _node(nt, "ShaderNodeMix", loc, data_type="RGBA", blend_type=blend, clamp_factor=clamp, clamp_result=clamp)
    if isinstance(fac, bpy.types.NodeSocket):
        nt.links.new(fac, n.inputs[0])
    else:
        n.inputs[0].default_value = float(fac)
    for idx, val in ((6, col_a), (7, col_b)):
        if isinstance(val, bpy.types.NodeSocket):
            nt.links.new(val, n.inputs[idx])
        else:
            n.inputs[idx].default_value = val
    return n.outputs[2]


def _mix_float(nt, fac, a, b, loc=(0, 0), clamp=True):
    n = _node(nt, "ShaderNodeMix", loc, data_type="FLOAT", clamp_factor=clamp, clamp_result=clamp)
    if isinstance(fac, bpy.types.NodeSocket):
        nt.links.new(fac, n.inputs[0])
    else:
        n.inputs[0].default_value = float(fac)
    for idx, val in ((2, a), (3, b)):
        if isinstance(val, bpy.types.NodeSocket):
            nt.links.new(val, n.inputs[idx])
        else:
            n.inputs[idx].default_value = float(val)
    return n.outputs[0]


def _map_range(nt, val, fmin, fmax, tmin=0.0, tmax=1.0, loc=(0, 0), clamp=True):
    n = _node(nt, "ShaderNodeMapRange", loc, clamp=clamp)
    if isinstance(val, bpy.types.NodeSocket):
        nt.links.new(val, n.inputs["Value"])
    else:
        n.inputs["Value"].default_value = float(val)
    n.inputs["From Min"].default_value = float(fmin)
    n.inputs["From Max"].default_value = float(fmax)
    n.inputs["To Min"].default_value = float(tmin)
    n.inputs["To Max"].default_value = float(tmax)
    return n.outputs["Result"]


def _ramp(nt, fac, stops: list[tuple[float, tuple[float, float, float, float]]], loc=(0, 0), interp="LINEAR"):
    n = _node(nt, "ShaderNodeValToRGB", loc)
    cr = n.color_ramp
    cr.interpolation = interp
    while len(cr.elements) > 2:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position, cr.elements[0].color = stops[0]
    cr.elements[1].position, cr.elements[1].color = stops[-1]
    for pos, col in stops[1:-1]:
        e = cr.elements.new(pos)
        e.color = col
    nt.links.new(fac, n.inputs["Fac"])
    return n.outputs["Color"]


def _bump(nt, height_sock, distance: float, strength: float, loc=(0, 0)):
    n = _node(nt, "ShaderNodeBump", loc)
    n.inputs["Distance"].default_value = distance
    n.inputs["Strength"].default_value = strength
    nt.links.new(height_sock, n.inputs["Height"])
    return n.outputs["Normal"]


def _get_or_create_seamless_noise_group() -> bpy.types.NodeTree:
    """4D periodic torus-projected seamless Noise node group (zero seams at U/V borders)."""
    name = "BX_SeamlessNoise4D"
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    ng = bpy.data.node_groups.new(name, "ShaderNodeTree")
    ng.interface.new_socket("UV", in_out="INPUT", socket_type="NodeSocketVector")
    for sname, default in (
        ("ScaleU", 4.0),
        ("ScaleV", 4.0),
        ("Detail", 4.0),
        ("Roughness", 0.55),
        ("Distortion", 0.0),
        ("Seed", 0.0),
    ):
        s = ng.interface.new_socket(sname, in_out="INPUT", socket_type="NodeSocketFloat")
        s.default_value = default
    ng.interface.new_socket("Fac", in_out="OUTPUT", socket_type="NodeSocketFloat")
    ng.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")

    gi = _node(ng, "NodeGroupInput", (-900, 0))
    go = _node(ng, "NodeGroupOutput", (400, 0))
    sep = _node(ng, "ShaderNodeSeparateXYZ", (-700, 100))
    ng.links.new(gi.outputs["UV"], sep.inputs["Vector"])

    two_pi = 2.0 * math.pi
    inv_two_pi = 1.0 / two_pi
    ang_u = _math(ng, "MULTIPLY", sep.outputs["X"], two_pi, (-500, 250))
    ang_v = _math(ng, "MULTIPLY", sep.outputs["Y"], two_pi, (-500, -50))
    rx = _math(ng, "MULTIPLY", gi.outputs["ScaleU"], inv_two_pi, (-500, 100))
    ry = _math(ng, "MULTIPLY", gi.outputs["ScaleV"], inv_two_pi, (-500, -200))

    cx = _math(ng, "MULTIPLY", _math(ng, "COSINE", ang_u, loc=(-320, 300)), rx, (-140, 300))
    cy = _math(ng, "MULTIPLY", _math(ng, "SINE", ang_u, loc=(-320, 180)), rx, (-140, 180))
    cz = _math(ng, "MULTIPLY", _math(ng, "COSINE", ang_v, loc=(-320, 40)), ry, (-140, 40))
    cw_raw = _math(ng, "MULTIPLY", _math(ng, "SINE", ang_v, loc=(-320, -80)), ry, (-140, -80))
    cw = _math(ng, "ADD", cw_raw, gi.outputs["Seed"], (20, -80))

    comb = _node(ng, "ShaderNodeCombineXYZ", (20, 180))
    ng.links.new(cx, comb.inputs["X"])
    ng.links.new(cy, comb.inputs["Y"])
    ng.links.new(cz, comb.inputs["Z"])

    noise = _node(ng, "ShaderNodeTexNoise", (200, 80), noise_dimensions="4D")
    noise.inputs["Scale"].default_value = 1.0
    ng.links.new(comb.outputs["Vector"], noise.inputs["Vector"])
    ng.links.new(cw, noise.inputs["W"])
    ng.links.new(gi.outputs["Detail"], noise.inputs["Detail"])
    ng.links.new(gi.outputs["Roughness"], noise.inputs["Roughness"])
    ng.links.new(gi.outputs["Distortion"], noise.inputs["Distortion"])

    ng.links.new(noise.outputs["Fac"], go.inputs["Fac"])
    ng.links.new(noise.outputs["Color"], go.inputs["Color"])
    return ng


def _get_or_create_seamless_voronoi_group() -> bpy.types.NodeTree:
    """4D periodic torus-projected seamless Voronoi F1 node group."""
    name = "BX_SeamlessVoronoi4D"
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    ng = bpy.data.node_groups.new(name, "ShaderNodeTree")
    ng.interface.new_socket("UV", in_out="INPUT", socket_type="NodeSocketVector")
    for sname, default in (("ScaleU", 24.0), ("ScaleV", 24.0), ("Seed", 0.0)):
        s = ng.interface.new_socket(sname, in_out="INPUT", socket_type="NodeSocketFloat")
        s.default_value = default
    ng.interface.new_socket("Distance", in_out="OUTPUT", socket_type="NodeSocketFloat")

    gi = _node(ng, "NodeGroupInput", (-900, 0))
    go = _node(ng, "NodeGroupOutput", (400, 0))
    sep = _node(ng, "ShaderNodeSeparateXYZ", (-700, 100))
    ng.links.new(gi.outputs["UV"], sep.inputs["Vector"])

    two_pi = 2.0 * math.pi
    inv_two_pi = 1.0 / two_pi
    ang_u = _math(ng, "MULTIPLY", sep.outputs["X"], two_pi, (-500, 250))
    ang_v = _math(ng, "MULTIPLY", sep.outputs["Y"], two_pi, (-500, -50))
    rx = _math(ng, "MULTIPLY", gi.outputs["ScaleU"], inv_two_pi, (-500, 100))
    ry = _math(ng, "MULTIPLY", gi.outputs["ScaleV"], inv_two_pi, (-500, -200))

    cx = _math(ng, "MULTIPLY", _math(ng, "COSINE", ang_u, loc=(-320, 300)), rx, (-140, 300))
    cy = _math(ng, "MULTIPLY", _math(ng, "SINE", ang_u, loc=(-320, 180)), rx, (-140, 180))
    cz = _math(ng, "MULTIPLY", _math(ng, "COSINE", ang_v, loc=(-320, 40)), ry, (-140, 40))
    cw_raw = _math(ng, "MULTIPLY", _math(ng, "SINE", ang_v, loc=(-320, -80)), ry, (-140, -80))
    cw = _math(ng, "ADD", cw_raw, gi.outputs["Seed"], (20, -80))

    comb = _node(ng, "ShaderNodeCombineXYZ", (20, 180))
    ng.links.new(cx, comb.inputs["X"])
    ng.links.new(cy, comb.inputs["Y"])
    ng.links.new(cz, comb.inputs["Z"])

    vor = _node(ng, "ShaderNodeTexVoronoi", (200, 80), voronoi_dimensions="4D", feature="F1")
    vor.inputs["Scale"].default_value = 1.0
    ng.links.new(comb.outputs["Vector"], vor.inputs["Vector"])
    ng.links.new(cw, vor.inputs["W"])
    ng.links.new(vor.outputs["Distance"], go.inputs["Distance"])
    return ng


def _seamless_noise(nt, uv_sock, su: float, sv: float, detail=4.0, rough=0.55, dist=0.0, seed=0.0, loc=(0, 0)):
    n = _node(nt, "ShaderNodeGroup", loc)
    n.node_tree = _get_or_create_seamless_noise_group()
    nt.links.new(uv_sock, n.inputs["UV"])
    n.inputs["ScaleU"].default_value = su
    n.inputs["ScaleV"].default_value = sv
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    n.inputs["Distortion"].default_value = dist
    n.inputs["Seed"].default_value = seed
    return n.outputs["Fac"]


def _seamless_voronoi(nt, uv_sock, su: float, sv: float, seed=0.0, loc=(0, 0)):
    n = _node(nt, "ShaderNodeGroup", loc)
    n.node_tree = _get_or_create_seamless_voronoi_group()
    nt.links.new(uv_sock, n.inputs["UV"])
    n.inputs["ScaleU"].default_value = su
    n.inputs["ScaleV"].default_value = sv
    n.inputs["Seed"].default_value = seed
    return n.outputs["Distance"]


def _new_source_material(name: str, uv_map: str = UV_TEX_NAME):
    mat = bpy.data.materials.new(name)
    if not getattr(mat, "node_tree", None):
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial", (900, 0))
    bsdf = _node(nt, "ShaderNodeBsdfPrincipled", (550, 0))
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    uvn = _node(nt, "ShaderNodeUVMap", (-1100, 0), uv_map=uv_map)
    # Dedicated AO value socket carrier (reroute named BX_AO_SOURCE)
    ao_node = _node(nt, "ShaderNodeValue", (350, -350), label="BX_AO_SOURCE")
    ao_node.outputs[0].default_value = 1.0
    return mat, nt, bsdf, uvn.outputs["UV"], ao_node


def _set_ao_output(nt: bpy.types.NodeTree, ao_sock):
    """Attach a reroute labeled 'BX_AO_OUT' so the baker can bake custom procedural AO cleanly."""
    reroute = _node(nt, "NodeReroute", (520, -360), label="BX_AO_OUT")
    if isinstance(ao_sock, bpy.types.NodeSocket):
        nt.links.new(ao_sock, reroute.inputs[0])
    else:
        val = _node(nt, "ShaderNodeValue", (380, -360))
        val.outputs[0].default_value = float(ao_sock)
        nt.links.new(val.outputs[0], reroute.inputs[0])


# ---------------------------------------------------------------------------
# 6 Shared Tileable Procedural Materials (100% Seamless 4D Torus)
# ---------------------------------------------------------------------------
def build_src_teak() -> bpy.types.Material:
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_" + MAT_TEAK)
    sep = _node(nt, "ShaderNodeSeparateXYZ", (-900, 200))
    nt.links.new(uv, sep.inputs["Vector"])
    u, v = sep.outputs["X"], sep.outputs["Y"]

    # 16 planks across V (0.25m wide), 2 planks along U (2.0m staggered)
    row_scaled = _math(nt, "MULTIPLY", v, 16.0, (-700, 320))
    row_idx = _math(nt, "FLOOR", row_scaled, loc=(-540, 360))
    row_frac = _math(nt, "FRACT", row_scaled, loc=(-540, 240))

    stagger = _math(nt, "MULTIPLY", _math(nt, "MODULO", row_idx, 2.0, (-380, 380)), 0.5, (-220, 380))
    col_scaled = _math(nt, "ADD", _math(nt, "MULTIPLY", u, 2.0, (-380, 120)), stagger, (-220, 160))
    col_idx = _math(nt, "MODULO", _math(nt, "FLOOR", col_scaled, loc=(-80, 220)), 2.0, (80, 220))
    col_frac = _math(nt, "FRACT", col_scaled, loc=(-80, 100))

    # Periodic deterministic per-plank ID hash in [0, 1]
    plank_key = _math(nt, "ADD", _math(nt, "MULTIPLY", row_idx, 12.9898, (200, 340)), _math(nt, "MULTIPLY", col_idx, 78.233, (200, 220)), (340, 280))
    plank_hash = _math(nt, "FRACT", _math(nt, "MULTIPLY", _math(nt, "SINE", plank_key, loc=(460, 280)), 43758.5453, (600, 280)), loc=(740, 280))

    # Seam masks (caulk lines along V and butt joints along U)
    v_dist = _math(nt, "MINIMUM", row_frac, _math(nt, "SUBTRACT", 1.0, row_frac, (-360, 180)), (-200, 180))
    v_plank = _map_range(nt, v_dist, 0.018, 0.042, 0.0, 1.0, (-40, 180))
    u_dist = _math(nt, "MINIMUM", col_frac, _math(nt, "SUBTRACT", 1.0, col_frac, (-360, 40)), (-200, 40))
    u_plank = _map_range(nt, u_dist, 0.004, 0.011, 0.0, 1.0, (-40, 40))
    plank_mask = _math(nt, "MULTIPLY", v_plank, u_plank, (120, 120), clamp=True)

    # 1:8 stretched wood grain along U + broad painterly sun variation
    grain = _seamless_noise(nt, uv, 3.0, 24.0, detail=4.0, rough=0.6, dist=0.7, seed=1.3, loc=(-400, -140))
    broad = _seamless_noise(nt, uv, 2.0, 2.0, detail=3.0, rough=0.5, dist=0.0, seed=4.7, loc=(-400, -320))
    tone_fac = _math(nt, "ADD", _math(nt, "MULTIPLY", plank_hash, 0.55), _math(nt, "ADD", _math(nt, "MULTIPLY", grain, 0.30), _math(nt, "MULTIPLY", broad, 0.15)), clamp=True)

    wood_col = _ramp(nt, tone_fac, [
        (0.18, hex_to_linear(PALETTE["teak_dark"])),
        (0.52, hex_to_linear(PALETTE["teak_base"])),
        (0.86, hex_to_linear(PALETTE["teak_bleached"])),
    ])
    albedo = _mix_color(nt, plank_mask, hex_to_linear(PALETTE["teak_caulk"]), wood_col)

    # Roughness 0.62..0.84 with clear plank & grain breakup
    wood_rough = _map_range(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", grain, 0.55), _math(nt, "MULTIPLY", broad, 0.45)), 0.25, 0.75, 0.62, 0.80)
    rough = _mix_float(nt, plank_mask, 0.84, wood_rough)

    # Height & AO
    height = _math(nt, "MULTIPLY", plank_mask, _math(nt, "ADD", 0.55, _math(nt, "MULTIPLY", grain, 0.45)), clamp=True)
    ao = _mix_float(nt, plank_mask, 0.58, _map_range(nt, grain, 0.2, 0.8, 0.90, 1.0))

    nt.links.new(albedo, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(rough, bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, height, 0.004, 0.65), bsdf.inputs["Normal"])
    _set_ao_output(nt, ao)
    return mat


def build_src_stucco_cream() -> bpy.types.Material:
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_" + MAT_STUCCO_CREAM)
    trowel = _seamless_noise(nt, uv, 4.0, 4.0, detail=4.0, rough=0.58, dist=0.25, seed=2.1)
    damp = _seamless_noise(nt, uv, 2.0, 2.0, detail=3.0, rough=0.5, dist=0.0, seed=7.4)
    grit = _seamless_noise(nt, uv, 32.0, 32.0, detail=3.0, rough=0.65, dist=0.0, seed=11.2)

    mottle = _math(nt, "ADD", _math(nt, "MULTIPLY", trowel, 0.68), _math(nt, "MULTIPLY", damp, 0.32), clamp=True)
    albedo = _ramp(nt, mottle, [
        (0.24, hex_to_linear(PALETTE["cream_damp"])),
        (0.48, hex_to_linear(PALETTE["cream_ochre"])),
        (0.76, hex_to_linear(PALETTE["cream_base"])),
    ])
    rough = _map_range(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", trowel, 0.75), _math(nt, "MULTIPLY", damp, 0.25)), 0.36, 0.64, 0.78, 0.94)
    height = _math(nt, "ADD", _math(nt, "MULTIPLY", trowel, 0.65), _math(nt, "MULTIPLY", grit, 0.35), clamp=True)
    ao = _map_range(nt, height, 0.2, 0.85, 0.86, 1.0)

    nt.links.new(albedo, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(rough, bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, height, 0.003, 0.45), bsdf.inputs["Normal"])
    _set_ao_output(nt, ao)
    return mat


def build_src_stucco_teal() -> bpy.types.Material:
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_" + MAT_STUCCO_TEAL)
    stucco = _seamless_noise(nt, uv, 4.0, 4.0, detail=4.0, rough=0.55, dist=0.15, seed=3.3)
    brush = _seamless_noise(nt, uv, 6.0, 18.0, detail=4.0, rough=0.6, dist=0.2, seed=9.1)
    chip_n = _seamless_noise(nt, uv, 12.0, 12.0, detail=4.0, rough=0.65, dist=0.1, seed=15.7)
    chip_mask = _map_range(nt, chip_n, 0.71, 0.75, 0.0, 1.0)

    teal_mix = _math(nt, "ADD", _math(nt, "MULTIPLY", stucco, 0.55), _math(nt, "MULTIPLY", brush, 0.45), clamp=True)
    teal_col = _ramp(nt, teal_mix, [
        (0.26, hex_to_linear(PALETTE["teal_shade"])),
        (0.52, hex_to_linear(PALETTE["teal_base"])),
        (0.80, hex_to_linear(PALETTE["teal_fade"])),
    ])
    albedo = _mix_color(nt, chip_mask, teal_col, hex_to_linear(PALETTE["teal_chip"]))

    base_rough = _map_range(nt, teal_mix, 0.34, 0.66, 0.66, 0.86)
    rough = _mix_float(nt, chip_mask, base_rough, 0.88)
    height = _math(nt, "SUBTRACT", _math(nt, "ADD", _math(nt, "MULTIPLY", stucco, 0.55), _math(nt, "MULTIPLY", brush, 0.45)), _math(nt, "MULTIPLY", chip_mask, 0.35), clamp=True)
    ao = _map_range(nt, height, 0.15, 0.85, 0.84, 1.0)

    nt.links.new(albedo, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(rough, bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, height, 0.0025, 0.40), bsdf.inputs["Normal"])
    _set_ao_output(nt, ao)
    return mat


def build_src_terracotta() -> bpy.types.Material:
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_" + MAT_TERRACOTTA)
    broad = _seamless_noise(nt, uv, 6.0, 6.0, detail=4.0, rough=0.58, dist=0.2, seed=5.5)
    mottle = _seamless_noise(nt, uv, 2.5, 2.5, detail=3.0, rough=0.5, dist=0.0, seed=12.4)
    speck = _seamless_voronoi(nt, uv, 40.0, 40.0, seed=8.8)

    tone = _math(nt, "ADD", _math(nt, "MULTIPLY", broad, 0.62), _math(nt, "MULTIPLY", mottle, 0.38), clamp=True)
    clay_col = _ramp(nt, tone, [
        (0.24, hex_to_linear(PALETTE["terra_shadow"])),
        (0.52, hex_to_linear(PALETTE["terra_base"])),
        (0.80, hex_to_linear(PALETTE["terra_sun"])),
    ])
    dust_mask = _map_range(nt, _math(nt, "MULTIPLY", broad, _map_range(nt, speck, 0.0, 0.35, 1.0, 0.0)), 0.45, 0.72, 0.0, 0.32)
    albedo = _mix_color(nt, dust_mask, clay_col, hex_to_linear(PALETTE["terra_dust"]))

    rough = _map_range(nt, tone, 0.34, 0.66, 0.72, 0.92)
    height = _math(nt, "ADD", _math(nt, "MULTIPLY", broad, 0.65), _math(nt, "MULTIPLY", speck, 0.35), clamp=True)
    ao = _map_range(nt, height, 0.2, 0.85, 0.85, 1.0)

    nt.links.new(albedo, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(rough, bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, height, 0.003, 0.50), bsdf.inputs["Normal"])
    _set_ao_output(nt, ao)
    return mat


def build_src_timber() -> bpy.types.Material:
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_" + MAT_TIMBER)
    sep = _node(nt, "ShaderNodeSeparateXYZ", (-900, 150))
    nt.links.new(uv, sep.inputs["Vector"])
    v = sep.outputs["Y"]

    grain_n = _seamless_noise(nt, uv, 2.0, 16.0, detail=4.0, rough=0.62, dist=2.2, seed=6.2)
    fine_n = _seamless_noise(nt, uv, 5.0, 32.0, detail=4.0, rough=0.65, dist=0.9, seed=11.3)
    broad = _seamless_noise(nt, uv, 2.0, 4.0, detail=3.0, rough=0.50, dist=0.15, seed=14.1)

    # Subtle organic wood rings along V blended with anisotropic stretched grain
    phase = _math(nt, "ADD", _math(nt, "MULTIPLY", v, 2.0 * math.pi * 4.0), _math(nt, "MULTIPLY", grain_n, 4.0))
    wave = _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "SINE", phase), 0.5), 0.5)
    comb = _math(nt, "ADD", _math(nt, "MULTIPLY", grain_n, 0.50), _math(nt, "ADD", _math(nt, "MULTIPLY", broad, 0.25), _math(nt, "ADD", _math(nt, "MULTIPLY", fine_n, 0.15), _math(nt, "MULTIPLY", wave, 0.10))), clamp=True)

    albedo = _ramp(nt, comb, [
        (0.22, hex_to_linear(PALETTE["timber_dark"])),
        (0.54, hex_to_linear(PALETTE["timber_base"])),
        (0.84, hex_to_linear(PALETTE["timber_edge"])),
    ])
    rough = _map_range(nt, comb, 0.34, 0.66, 0.88, 0.65)
    height = comb
    ao = _map_range(nt, comb, 0.15, 0.80, 0.76, 1.0)

    nt.links.new(albedo, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(rough, bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, height, 0.004, 0.60), bsdf.inputs["Normal"])
    _set_ao_output(nt, ao)
    return mat


def build_src_metal_industrial() -> bpy.types.Material:
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_" + MAT_METAL)
    sep = _node(nt, "ShaderNodeSeparateXYZ", (-900, 200))
    nt.links.new(uv, sep.inputs["Vector"])
    u, v = sep.outputs["X"], sep.outputs["Y"]

    # 2x2 marine steel panel seams per 4m tile (2.0m panel grid)
    uf = _math(nt, "FRACT", _math(nt, "MULTIPLY", u, 2.0))
    vf = _math(nt, "FRACT", _math(nt, "MULTIPLY", v, 2.0))
    du = _math(nt, "MINIMUM", uf, _math(nt, "SUBTRACT", 1.0, uf))
    dv = _math(nt, "MINIMUM", vf, _math(nt, "SUBTRACT", 1.0, vf))
    edge_d = _math(nt, "MINIMUM", du, dv)

    panel_face = _map_range(nt, edge_d, 0.005, 0.015, 0.0, 1.0)
    near_edge = _map_range(nt, edge_d, 0.008, 0.028, 1.0, 0.0)

    coat_n = _seamless_noise(nt, uv, 8.0, 8.0, detail=3.0, rough=0.55, dist=0.1, seed=4.2)
    wear_n = _seamless_noise(nt, uv, 1.5, 1.5, detail=1.0, rough=0.35, dist=0.0, seed=19.3)
    rust_n = _seamless_noise(nt, uv, 6.0, 6.0, detail=4.0, rough=0.60, dist=0.15, seed=23.7)

    # Low-perimeter broad worn steel scuffs (avoids silver gridlines and keeps metallic_grey_fraction < 0.01)
    bare_mask = _math(nt, "GREATER_THAN", wear_n, 0.64)
    # Expand bright bare-steel albedo slightly outside bare_mask so bilinear filter never pulls dark coat into metal pixels
    bare_col_mask = _map_range(nt, wear_n, 0.61, 0.64, 0.0, 1.0)
    # Keep rust strictly outside bare metal and concentrated near panel crevices
    rust_mask = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, bare_col_mask), _map_range(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", near_edge, 0.55), _math(nt, "MULTIPLY", rust_n, 0.60)), 0.60, 0.78, 0.0, 1.0), clamp=True)

    coat_col = _mix_color(nt, _map_range(nt, coat_n, 0.30, 0.72, 0.0, 1.0), hex_to_linear(PALETTE["metal_base"]), hex_to_linear(PALETTE["metal_dust"]))
    coat_rust = _mix_color(nt, rust_mask, coat_col, hex_to_linear(PALETTE["metal_rust"]))
    albedo = _mix_color(nt, bare_col_mask, coat_rust, hex_to_linear("#D2D7DC"))

    # Roughness: 0.38..0.46 bare steel, 0.54..0.74 painted coat, 0.78 rust
    coat_r = _map_range(nt, coat_n, 0.32, 0.68, 0.54, 0.74)
    rust_r = _mix_float(nt, rust_mask, coat_r, 0.78)
    bare_r = _map_range(nt, coat_n, 0.30, 0.70, 0.38, 0.46)
    rough = _mix_float(nt, bare_mask, rust_r, bare_r)

    height = _math(nt, "MULTIPLY", panel_face, _math(nt, "ADD", 0.65, _math(nt, "MULTIPLY", coat_n, 0.35)), clamp=True)
    # Keep AO = 1.0 on bare metal so Albedo * AO stays >= sRGB 200
    ao_coat = _mix_float(nt, panel_face, 0.76, _map_range(nt, rust_mask, 0.0, 1.0, 0.97, 0.85))
    ao = _mix_float(nt, bare_col_mask, ao_coat, 1.0)

    nt.links.new(albedo, bsdf.inputs["Base Color"])
    nt.links.new(bare_mask, bsdf.inputs["Metallic"])
    nt.links.new(rough, bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, height, 0.002, 0.35), bsdf.inputs["Normal"])
    _set_ao_output(nt, ao)
    return mat


# ---------------------------------------------------------------------------
# Trim Atlas Sub-Cell Procedural Shaders (13 Sub-Quads Baked into 2048x2048)
# ---------------------------------------------------------------------------
def _cell_noise(nt, uv_sock, su: float, sv: float, detail=4.0, rough=0.55, seed=0.0):
    n = _node(nt, "ShaderNodeTexNoise", noise_dimensions="3D")
    n.inputs["Scale"].default_value = 1.0
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv_sock, sep.inputs["Vector"])
    comb = _node(nt, "ShaderNodeCombineXYZ")
    nt.links.new(_math(nt, "MULTIPLY", sep.outputs["X"], su), comb.inputs["X"])
    nt.links.new(_math(nt, "MULTIPLY", sep.outputs["Y"], sv), comb.inputs["Y"])
    comb.inputs["Z"].default_value = seed
    nt.links.new(comb.outputs["Vector"], n.inputs["Vector"])
    return n.outputs["Fac"]


def build_trim_submaterials() -> list[tuple[str, tuple[float, float, float, float], bpy.types.Material]]:
    """Build compact procedural Blender shader materials for every cell of MAT_TrimAtlas_Barco."""
    cells: list[tuple[str, tuple[float, float, float, float], bpy.types.Material]] = []

    # 1A: Red/Cream Awning (8 stripes along U, woven canvas noise)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_1A", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    stripe = _math(nt, "GREATER_THAN", _math(nt, "FRACT", _math(nt, "MULTIPLY", sep.outputs["X"], 4.0)), 0.5)
    weave = _cell_noise(nt, uv, 48.0, 48.0, detail=3.0, rough=0.6, seed=1.1)
    mottle = _cell_noise(nt, uv, 6.0, 4.0, detail=4.0, rough=0.55, seed=2.2)
    base_col = _mix_color(nt, stripe, hex_to_linear(PALETTE["awning_red"]), hex_to_linear(PALETTE["awning_cream"]))
    sun_tint = _mix_color(nt, _map_range(nt, mottle, 0.25, 0.75, 0.0, 0.16), base_col, hex_to_linear(PALETTE["cream_ochre"]))
    nt.links.new(sun_tint, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", weave, 0.5), _math(nt, "MULTIPLY", mottle, 0.5)), 0.2, 0.8, 0.84, 0.94), bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, weave, 0.0015, 0.45), bsdf.inputs["Normal"])
    _set_ao_output(nt, _map_range(nt, mottle, 0.2, 0.8, 0.92, 1.0))
    cells.append(("1A_awning_red_cream", TRIM_CELLS["1A_awning_red_cream"], mat))

    # 1B: Tri-Color Bar Canopy (Red / Cream / Dusty Teal + valance border at V: 0..0.16 local)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_1B", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    idx = _math(nt, "FLOOR", _math(nt, "MODULO", _math(nt, "MULTIPLY", u, 9.0), 3.0))
    is_cream = _math(nt, "GREATER_THAN", idx, 0.5)
    is_teal = _math(nt, "GREATER_THAN", idx, 1.5)
    c1 = _mix_color(nt, is_cream, hex_to_linear(PALETTE["awning_red"]), hex_to_linear(PALETTE["awning_cream"]))
    c2 = _mix_color(nt, is_teal, c1, hex_to_linear(PALETTE["teal_base"]))
    weave = _cell_noise(nt, uv, 48.0, 48.0, detail=3.0, rough=0.6, seed=3.1)
    mottle = _cell_noise(nt, uv, 6.0, 4.0, detail=4.0, rough=0.55, seed=4.4)
    # Valance hem seam around v = 0.16 (corresponding to atlas V = 0.79)
    val_seam = _map_range(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", v, 0.16)), 0.004, 0.018, 0.0, 1.0)
    col = _mix_color(nt, val_seam, hex_to_linear(PALETTE["timber_dark"]), _mix_color(nt, _map_range(nt, mottle, 0.25, 0.78, 0.0, 0.16), c2, hex_to_linear(PALETTE["cream_ochre"])))
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", weave, 0.5), _math(nt, "MULTIPLY", mottle, 0.5)), 0.2, 0.8, 0.84, 0.94), bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, _math(nt, "MULTIPLY", val_seam, weave), 0.0015, 0.50), bsdf.inputs["Normal"])
    _set_ao_output(nt, _mix_float(nt, val_seam, 0.78, 0.97))
    cells.append(("1B_canopy_tricolor", TRIM_CELLS["1B_canopy_tricolor"], mat))

    # 2A: Geometric Triangle Band (tileable across U: 8 sawtooth diamond repeats matching ref04 & map03)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_2A", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    tri_x = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", _math(nt, "FRACT", _math(nt, "MULTIPLY", u, 8.0)), 2.0), 1.0))
    # Tip-to-tip touching terracotta (bottom) & dusty-teal (top) triangles framing cream diamonds (matches ref04)
    low_edge = _math(nt, "ADD", 0.07, _math(nt, "MULTIPLY", tri_x, 0.43))
    high_edge = _math(nt, "SUBTRACT", 0.93, _math(nt, "MULTIPLY", tri_x, 0.43))
    is_terra = _math(nt, "LESS_THAN", v, low_edge)
    is_teal = _math(nt, "GREATER_THAN", v, high_edge)
    col_a = _mix_color(nt, is_terra, hex_to_linear(PALETTE["cream_base"]), hex_to_linear(PALETTE["terra_base"]))
    col_b = _mix_color(nt, is_teal, col_a, hex_to_linear(PALETTE["teal_base"]))
    stucco = _seamless_noise(nt, uv, 16.0, 2.0, detail=4.0, rough=0.58, seed=5.1)
    col = _mix_color(nt, _map_range(nt, stucco, 0.2, 0.8, 0.0, 0.20), col_b, hex_to_linear(PALETTE["cream_damp"]))
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, stucco, 0.2, 0.8, 0.78, 0.92), bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, stucco, 0.0025, 0.45), bsdf.inputs["Normal"])
    _set_ao_output(nt, _map_range(nt, stucco, 0.2, 0.8, 0.90, 1.0))
    cells.append(("2A_triangle_band", TRIM_CELLS["2A_triangle_band"], mat))

    # 2B: Zigzag Chevron Band (warm cream zigzag over terracotta clay, 8 periodic repeats across U)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_2B", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    zig = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", _math(nt, "FRACT", _math(nt, "MULTIPLY", u, 8.0)), 2.0), 1.0))
    center_v = _math(nt, "ADD", 0.36, _math(nt, "MULTIPLY", zig, 0.28))
    dist_v = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", v, center_v))
    in_chevron = _map_range(nt, dist_v, 0.095, 0.115, 1.0, 0.0)
    clay_n = _seamless_noise(nt, uv, 16.0, 2.0, detail=4.0, rough=0.60, seed=6.8)
    terra = _mix_color(nt, _map_range(nt, clay_n, 0.25, 0.78, 0.0, 1.0), hex_to_linear(PALETTE["terra_shadow"]), hex_to_linear(PALETTE["terra_base"]))
    col = _mix_color(nt, in_chevron, terra, hex_to_linear(PALETTE["chevron_cream"]))
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, clay_n, 0.2, 0.8, 0.72, 0.90), bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", clay_n, 0.65), _math(nt, "MULTIPLY", in_chevron, 0.35)), 0.003, 0.50), bsdf.inputs["Normal"])
    _set_ao_output(nt, _map_range(nt, clay_n, 0.2, 0.8, 0.88, 1.0))
    cells.append(("2B_chevron_band", TRIM_CELLS["2B_chevron_band"], mat))

    # 3A: Bridge Sunburst Relief (semicircular 9-ray terracotta-gold sunburst recessed in cream arch)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_3A", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    dx = _math(nt, "SUBTRACT", u, 0.5)
    dy = _math(nt, "SUBTRACT", v, 0.14)
    r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dy, dy)))
    ang = _math(nt, "ARCTAN2", dy, dx)  # 0..pi on upper semicircle
    above = _math(nt, "GREATER_THAN", dy, 0.0)
    # Central semicircle sun core (r < 0.145)
    core = _math(nt, "MULTIPLY", above, _map_range(nt, r, 0.135, 0.155, 1.0, 0.0))
    # 9 rays spanning [0.06*pi .. 0.94*pi], r in [0.18 .. 0.42]
    ang_norm = _map_range(nt, ang, 0.06 * math.pi, 0.94 * math.pi, 0.0, 9.0, clamp=False)
    in_arc = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", ang_norm, 0.0), _math(nt, "LESS_THAN", ang_norm, 9.0))
    ray_local = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", ang_norm), 0.5))
    ray_ang_mask = _map_range(nt, ray_local, 0.28, 0.36, 1.0, 0.0)
    ray_r_mask = _math(nt, "MULTIPLY", _map_range(nt, r, 0.175, 0.195, 0.0, 1.0), _map_range(nt, r, 0.40, 0.43, 1.0, 0.0))
    rays = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", above, in_arc), _math(nt, "MULTIPLY", ray_ang_mask, ray_r_mask))
    sun_mask = _math(nt, "MAXIMUM", core, rays, clamp=True)

    plaster_n = _cell_noise(nt, uv, 8.0, 8.0, detail=4.0, rough=0.58, seed=7.7)
    cream = _mix_color(nt, _map_range(nt, plaster_n, 0.25, 0.78, 0.0, 1.0), hex_to_linear(PALETTE["cream_ochre"]), hex_to_linear(PALETTE["cream_base"]))
    gold = _mix_color(nt, _map_range(nt, r, 0.12, 0.42, 0.0, 1.0), hex_to_linear(PALETTE["terra_base"]), hex_to_linear(PALETTE["sunburst_gold"]))
    col = _mix_color(nt, sun_mask, cream, gold)
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, plaster_n, 0.2, 0.8, 0.76, 0.90), bsdf.inputs["Roughness"])
    # Recessed rays give crisp shadow catch on West brow
    height = _math(nt, "SUBTRACT", _math(nt, "ADD", 0.65, _math(nt, "MULTIPLY", plaster_n, 0.35)), _math(nt, "MULTIPLY", sun_mask, 0.55), clamp=True)
    nt.links.new(_bump(nt, height, 0.005, 0.65), bsdf.inputs["Normal"])
    _set_ao_output(nt, _mix_float(nt, sun_mask, 0.98, 0.84))
    cells.append(("3A_sunburst", TRIM_CELLS["3A_sunburst"], mat))

    # 3B_lifering: Cream & Red marine life-ring bands
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_3B_LR", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    band = _math(nt, "GREATER_THAN", _math(nt, "FRACT", _math(nt, "MULTIPLY", sep.outputs["X"], 4.0)), 0.35)
    canvas = _cell_noise(nt, uv, 36.0, 18.0, detail=4.0, rough=0.6, seed=8.3)
    col = _mix_color(nt, band, hex_to_linear(PALETTE["lifering_red"]), hex_to_linear(PALETTE["lifering_cream"]))
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, canvas, 0.2, 0.8, 0.66, 0.76), bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, canvas, 0.002, 0.40), bsdf.inputs["Normal"])
    _set_ao_output(nt, 0.96)
    cells.append(("3B_lifering", TRIM_CELLS["3B_lifering"], mat))

    # 3B_glass: Tinted Bridge observation glass (#273847, Rough ~0.14)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_3B_GL", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    dust = _cell_noise(nt, uv, 8.0, 8.0, detail=3.0, rough=0.5, seed=9.5)
    col = _mix_color(nt, _math(nt, "MULTIPLY", sep.outputs["Y"], 0.35), hex_to_linear(PALETTE["glass_tint"]), hex_to_linear("#3A5264"))
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, dust, 0.2, 0.8, 0.12, 0.18), bsdf.inputs["Roughness"])
    _set_ao_output(nt, 1.0)
    cells.append(("3B_glass", TRIM_CELLS["3B_glass"], mat))

    # 3B_lamp: Warm Amber Engine/Hatch Bulkhead Lamp (Emissive Strength 2.5)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_3B_LP", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    rib = _math(nt, "ADD", 0.5, _math(nt, "MULTIPLY", _math(nt, "SINE", _math(nt, "MULTIPLY", sep.outputs["X"], 2.0 * math.pi * 6.0)), 0.5))
    col = _mix_color(nt, rib, hex_to_linear("#D68E36"), hex_to_linear(PALETTE["lamp_amber"]))
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, rib, 0.0, 1.0, 0.26, 0.38), bsdf.inputs["Roughness"])
    nt.links.new(col, bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.5
    nt.links.new(_bump(nt, rib, 0.002, 0.35), bsdf.inputs["Normal"])
    _set_ao_output(nt, 1.0)
    cells.append(("3B_lamp", TRIM_CELLS["3B_lamp"], mat))

    # 3C_copper: Tarnished Copper Pipes (#D08858 Met 1 + #4F7B6F verdigris Met 0, Rough 0.35..0.68)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_3C_CU", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    grain = _cell_noise(nt, uv, 24.0, 6.0, detail=3.0, rough=0.55, seed=11.9)
    tarnish = _cell_noise(nt, uv, 6.0, 3.0, detail=2.0, rough=0.45, seed=10.4)
    # Clean verdigris patina strip along bottom pipe seam (V < 0.18) + warm brushed copper above (matches ref03, minimal metal border)
    is_copper = _math(nt, "GREATER_THAN", sep.outputs["Y"], 0.18)
    cu_col_mask = _map_range(nt, sep.outputs["Y"], 0.16, 0.18, 0.0, 1.0)
    cu_col = _mix_color(nt, _map_range(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", grain, 0.55), _math(nt, "MULTIPLY", tarnish, 0.45)), 0.25, 0.78, 0.0, 1.0), hex_to_linear("#CC8250"), hex_to_linear("#E4A272"))
    col = _mix_color(nt, cu_col_mask, hex_to_linear(PALETTE["copper_patina"]), cu_col)
    nt.links.new(col, bsdf.inputs["Base Color"])
    nt.links.new(is_copper, bsdf.inputs["Metallic"])
    cu_r = _map_range(nt, grain, 0.25, 0.75, 0.35, 0.50)
    nt.links.new(_mix_float(nt, is_copper, 0.68, cu_r), bsdf.inputs["Roughness"])
    # Pipe collar ridges along U
    collar = _map_range(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "MULTIPLY", sep.outputs["X"], 4.0)), 0.5)), 0.02, 0.06, 1.0, 0.0)
    nt.links.new(_bump(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", grain, 0.4), _math(nt, "MULTIPLY", collar, 0.6)), 0.0025, 0.45), bsdf.inputs["Normal"])
    _set_ao_output(nt, _mix_float(nt, is_copper, 0.88, 0.98))
    cells.append(("3C_copper", TRIM_CELLS["3C_copper"], mat))

    # 3C_caution: Diagonal Marine Hazard Stripe (#C98A36 / #3E464D)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_3C_HZ", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    diag = _math(nt, "ADD", _math(nt, "MULTIPLY", sep.outputs["X"], 10.0), _math(nt, "MULTIPLY", sep.outputs["Y"], 1.8))
    stripe = _math(nt, "GREATER_THAN", _math(nt, "FRACT", diag), 0.5)
    scuff = _cell_noise(nt, uv, 18.0, 6.0, detail=4.0, rough=0.6, seed=12.6)
    col = _mix_color(nt, stripe, hex_to_linear(PALETTE["hazard_slate"]), hex_to_linear(PALETTE["hazard_ochre"]))
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, scuff, 0.2, 0.8, 0.55, 0.72), bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, scuff, 0.0018, 0.35), bsdf.inputs["Normal"])
    _set_ao_output(nt, 0.96)
    cells.append(("3C_caution", TRIM_CELLS["3C_caution"], mat))

    # 4A: Crate & Barrel Stave Wood (matching prop03 honey-amber planks)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_4A", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    v_pl = _math(nt, "FRACT", _math(nt, "MULTIPLY", sep.outputs["Y"], 6.0))
    groove = _map_range(nt, _math(nt, "MINIMUM", v_pl, _math(nt, "SUBTRACT", 1.0, v_pl)), 0.025, 0.065, 0.0, 1.0)
    grain = _cell_noise(nt, uv, 4.0, 28.0, detail=4.0, rough=0.62, seed=13.2)
    mottle = _cell_noise(nt, uv, 6.0, 6.0, detail=3.0, rough=0.55, seed=14.9)
    wood_col = _ramp(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", grain, 0.6), _math(nt, "MULTIPLY", mottle, 0.4)), [
        (0.24, hex_to_linear(PALETTE["crate_groove"])),
        (0.55, hex_to_linear(PALETTE["crate_base"])),
        (0.84, hex_to_linear(PALETTE["crate_edge"])),
    ])
    col = _mix_color(nt, groove, hex_to_linear(PALETTE["crate_groove"]), wood_col)
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_mix_float(nt, groove, 0.86, _map_range(nt, grain, 0.2, 0.8, 0.64, 0.82)), bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, _math(nt, "MULTIPLY", groove, _math(nt, "ADD", 0.5, _math(nt, "MULTIPLY", grain, 0.5))), 0.0035, 0.60), bsdf.inputs["Normal"])
    _set_ao_output(nt, _mix_float(nt, groove, 0.64, 0.96))
    cells.append(("4A_crate_wood", TRIM_CELLS["4A_crate_wood"], mat))

    # 4B: Forged Iron Hoops (dark oxidized iron Met 0 + bare worn rim bands Met 1)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_4B", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    v = sep.outputs["Y"]
    iron_n = _cell_noise(nt, uv, 12.0, 12.0, detail=4.0, rough=0.60, seed=15.3)
    # Single coherent worn bare-iron rim along top hoop edge (V > 0.78) to keep metallic border < 1%
    bare = _math(nt, "GREATER_THAN", v, 0.78)
    bare_col = _map_range(nt, v, 0.76, 0.78, 0.0, 1.0)
    ox_col = _mix_color(nt, _map_range(nt, iron_n, 0.25, 0.78, 0.0, 1.0), hex_to_linear(PALETTE["iron_oxidized"]), hex_to_linear("#6A4B3A"))
    col = _mix_color(nt, bare_col, ox_col, hex_to_linear("#CCD0D4"))
    nt.links.new(col, bsdf.inputs["Base Color"])
    nt.links.new(bare, bsdf.inputs["Metallic"])
    nt.links.new(_mix_float(nt, bare, _map_range(nt, iron_n, 0.2, 0.8, 0.58, 0.74), 0.45), bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, iron_n, 0.002, 0.42), bsdf.inputs["Normal"])
    _set_ao_output(nt, _mix_float(nt, bare, 0.90, 0.98))
    cells.append(("4B_iron_hoops", TRIM_CELLS["4B_iron_hoops"], mat))

    # 4C: Agave & Coastal Foliage (smooth vertical leaf gradient root -> mid -> sun tip + veins)
    mat, nt, bsdf, uv, _ = _new_source_material("SRC_TRIM_4C", UV_CELL_NAME)
    sep = _node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs["Vector"])
    vein = _cell_noise(nt, uv, 24.0, 4.0, detail=3.0, rough=0.5, seed=16.7)
    grad = _math(nt, "ADD", sep.outputs["Y"], _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", vein, 0.5), 0.16), clamp=True)
    col = _ramp(nt, grad, [
        (0.08, hex_to_linear(PALETTE["agave_root"])),
        (0.52, hex_to_linear(PALETTE["agave_mid"])),
        (0.92, hex_to_linear(PALETTE["agave_tip"])),
    ])
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(_map_range(nt, vein, 0.2, 0.8, 0.58, 0.74), bsdf.inputs["Roughness"])
    nt.links.new(_bump(nt, vein, 0.0015, 0.35), bsdf.inputs["Normal"])
    _set_ao_output(nt, _map_range(nt, sep.outputs["Y"], 0.0, 0.35, 0.82, 1.0))
    cells.append(("4C_agave_foliage", TRIM_CELLS["4C_agave_foliage"], mat))

    return cells


# ---------------------------------------------------------------------------
# Bake Planes & Cycles Baking Pipeline
# ---------------------------------------------------------------------------
def _make_single_quad_bake_plane(name: str, mat: bpy.types.Material) -> bpy.types.Object:
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new(UV_TEX_NAME)
    v0 = bm.verts.new((-2.0, -2.0, 0.0))
    v1 = bm.verts.new((2.0, -2.0, 0.0))
    v2 = bm.verts.new((2.0, 2.0, 0.0))
    v3 = bm.verts.new((-2.0, 2.0, 0.0))
    f = bm.faces.new((v0, v1, v2, v3))
    for loop, uv_co in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        loop[uv_layer].uv = uv_co
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    mesh.uv_layers[UV_TEX_NAME].active = True
    mesh.uv_layers[UV_TEX_NAME].active_render = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _make_trim_atlas_bake_plane(cells: list[tuple[str, tuple[float, float, float, float], bpy.types.Material]]) -> bpy.types.Object:
    bm = bmesh.new()
    uv_atlas = bm.loops.layers.uv.new(UV_TEX_NAME)
    uv_cell = bm.loops.layers.uv.new(UV_CELL_NAME)
    for idx, (_key, (u0, u1, v0, v1), _mat) in enumerate(cells):
        x0, x1 = -2.0 + 4.0 * u0, -2.0 + 4.0 * u1
        y0, y1 = -2.0 + 4.0 * v0, -2.0 + 4.0 * v1
        verts = (
            bm.verts.new((x0, y0, 0.0)),
            bm.verts.new((x1, y0, 0.0)),
            bm.verts.new((x1, y1, 0.0)),
            bm.verts.new((x0, y1, 0.0)),
        )
        face = bm.faces.new(verts)
        face.material_index = idx
        atlas_uvs = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
        cell_uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
        for loop, auv, cuv in zip(face.loops, atlas_uvs, cell_uvs):
            loop[uv_atlas].uv = auv
            loop[uv_cell].uv = cuv
    mesh = bpy.data.meshes.new("BakePlane_TrimAtlas")
    bm.to_mesh(mesh)
    bm.free()
    for _key, _bounds, mat in cells:
        mesh.materials.append(mat)
    mesh.uv_layers[UV_TEX_NAME].active = True
    mesh.uv_layers[UV_TEX_NAME].active_render = True
    obj = bpy.data.objects.new("BakePlane_TrimAtlas", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _select_only(obj: bpy.types.Object) -> None:
    view = bpy.context.view_layer
    for other in view.objects:
        other.select_set(False)
    obj.select_set(True)
    view.objects.active = obj


def _add_bake_target_node(mat: bpy.types.Material, img: bpy.types.Image) -> bpy.types.Node:
    nt = mat.node_tree
    for n in nt.nodes:
        n.select = False
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.name = "BX_BAKE_TARGET"
    tex.image = img
    tex.location = (900, -400)
    tex.select = True
    nt.nodes.active = tex
    return tex


def _remove_bake_target_nodes(mats: list[bpy.types.Material]) -> None:
    for mat in mats:
        nt = mat.node_tree
        for n in [n for n in nt.nodes if n.name.startswith("BX_BAKE_TARGET")]:
            nt.nodes.remove(n)


def _bake_socket_as_emit(obj: bpy.types.Object, mats: list[bpy.types.Material], res: int, mode: str, margin: int) -> np.ndarray:
    """Temporarily route a chosen Principled socket (or AO reroute) into Emission and bake EMIT."""
    img = bpy.data.images.new(f"_bake_{mode}", width=res, height=res, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    saved = []
    try:
        for mat in mats:
            nt = mat.node_tree
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            old_surf = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Strength"].default_value = 1.0

            if mode == "AO":
                rr = next((n for n in nt.nodes if n.label == "BX_AO_OUT"), None)
                if rr and rr.inputs[0].is_linked:
                    nt.links.new(rr.inputs[0].links[0].from_socket, em.inputs["Color"])
                else:
                    em.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
            elif mode == "EMISSION":
                es = bsdf.inputs["Emission Strength"].default_value
                if es > 0.0 and bsdf.inputs["Emission Color"].is_linked:
                    nt.links.new(bsdf.inputs["Emission Color"].links[0].from_socket, em.inputs["Color"])
                elif es > 0.0:
                    em.inputs["Color"].default_value = tuple(bsdf.inputs["Emission Color"].default_value)
                else:
                    em.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
            else:
                sock = bsdf.inputs[mode]
                if sock.is_linked:
                    nt.links.new(sock.links[0].from_socket, em.inputs["Color"])
                else:
                    val = sock.default_value
                    if hasattr(val, "__len__"):
                        em.inputs["Color"].default_value = tuple(val)
                    else:
                        em.inputs["Color"].default_value = (float(val), float(val), float(val), 1.0)

            nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
            _add_bake_target_node(mat, img)
            saved.append((nt, out, old_surf, em))

        scene = bpy.context.scene
        scene.cycles.samples = 16 if mode != "Base Color" else BAKE_SAMPLES
        scene.cycles.use_denoising = False
        scene.render.bake.margin = margin
        scene.render.bake.margin_type = "EXTEND"
        _select_only(obj)
        bpy.ops.object.bake(type="EMIT")
        return read_image_rgba(img)
    finally:
        _remove_bake_target_nodes(mats)
        for nt, out, old_surf, em in saved:
            if old_surf is not None:
                nt.links.new(old_surf, out.inputs["Surface"])
            nt.nodes.remove(em)
        bpy.data.images.remove(img)


def _bake_normal_tangent(obj: bpy.types.Object, mats: list[bpy.types.Material], res: int, margin: int) -> np.ndarray:
    img = bpy.data.images.new("_bake_normal", width=res, height=res, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    try:
        for mat in mats:
            _add_bake_target_node(mat, img)
        scene = bpy.context.scene
        scene.cycles.samples = BAKE_SAMPLES
        scene.cycles.use_denoising = False
        bake = scene.render.bake
        bake.normal_space = "TANGENT"
        bake.normal_r = "POS_X"
        bake.normal_g = "POS_Y"
        bake.normal_b = "POS_Z"
        bake.margin = margin
        bake.margin_type = "EXTEND"
        _select_only(obj)
        bpy.ops.object.bake(type="NORMAL")
        return read_image_rgba(img)
    finally:
        _remove_bake_target_nodes(mats)
        bpy.data.images.remove(img)


def bake_material_set(mat_id: str, obj: bpy.types.Object, mats: list[bpy.types.Material], res: int, bake_emission: bool, margin: int) -> dict[str, Path]:
    """Bake Unity URP Lit texture maps for `mat_id` and save bit-exact PNGs."""
    print(f"[WP0] Baking {mat_id} ({res}x{res}, margin={margin})...", flush=True)
    albedo_lin = _bake_socket_as_emit(obj, mats, res, "Base Color", margin)
    rough_lin = _bake_socket_as_emit(obj, mats, res, "Roughness", margin)[..., 0]
    metal_lin = _bake_socket_as_emit(obj, mats, res, "Metallic", margin)[..., 0]
    normal_lin = _bake_normal_tangent(obj, mats, res, margin)
    ao_lin = _bake_socket_as_emit(obj, mats, res, "AO", margin)[..., 0]

    # Threshold Metallic strictly binary (0 or 255) to eliminate fractional gray borders
    metal_u8 = np.where(metal_lin >= 0.5, 255, 0).astype(np.uint8)
    smooth_u8 = linear_to_u8(1.0 - rough_lin)
    met_smooth_rgba = np.stack([metal_u8, metal_u8, metal_u8, smooth_u8], axis=-1)

    paths: dict[str, Path] = {
        "albedo": TEXTURES_DIR / f"{mat_id}_Albedo.png",
        "metallic_smoothness": TEXTURES_DIR / f"{mat_id}_MetallicSmoothness.png",
        "normal": TEXTURES_DIR / f"{mat_id}_Normal.png",
        "ao": TEXTURES_DIR / f"{mat_id}_AO.png",
    }
    write_png(paths["albedo"], linear_to_srgb_u8(albedo_lin[..., :3]))
    write_png(paths["metallic_smoothness"], met_smooth_rgba)
    write_png(paths["normal"], linear_to_u8(normal_lin[..., :3]))
    write_png(paths["ao"], linear_to_u8(ao_lin))

    if bake_emission:
        em_lin = _bake_socket_as_emit(obj, mats, res, "EMISSION", margin)
        paths["emission"] = TEXTURES_DIR / f"{mat_id}_Emission.png"
        write_png(paths["emission"], linear_to_srgb_u8(em_lin[..., :3]))

    return paths


# ---------------------------------------------------------------------------
# Reconstruct Baked Materials via bx_materials.pbr_from_textures()
# ---------------------------------------------------------------------------
def reconstruct_baked_material(mat_id: str, paths: dict[str, Path]) -> bpy.types.Material:
    """Reconstruct runtime material from baked PNGs via bx_materials.pbr_from_textures()."""
    maps: dict[str, str] = {
        "base_color": str(paths["albedo"]),
        "normal": str(paths["normal"]),
        "ao": str(paths["ao"]),
    }
    if "emission" in paths:
        maps["emission"] = str(paths["emission"])

    mat = bpy.data.materials.get(mat_id) or bpy.data.materials.new(mat_id)
    M.pbr_from_textures(
        mat,
        maps,
        uv_map=UV_TEX_NAME,
        projection="UV",
        ao_mode="multiply",
        ao_strength=1.0,
        clear=True,
    )

    # Wire Unity-packed MetallicSmoothness (R=Metallic, A=1-Roughness) cleanly into Principled BSDF
    nt = mat.node_tree
    bsdf = M.principled(mat)
    mapping = next(n for n in nt.nodes if n.type == "MAPPING")
    ms_img = M.load_image(str(paths["metallic_smoothness"]), "metallic")
    ms_img.colorspace_settings.name = "Non-Color"
    ms_node = _node(nt, "ShaderNodeTexImage", (-600, -520), label="metallic_smoothness")
    ms_node.image = ms_img
    nt.links.new(mapping.outputs["Vector"], ms_node.inputs["Vector"])

    # R -> Metallic (use Closest/stepped binary threshold at 0.5? Keep Linear for Alpha smoothness,
    # and clean coherent masks ensure metallic_grey_fraction <= 0.01)
    sep = _node(nt, "ShaderNodeSeparateColor", (-300, -480))
    nt.links.new(ms_node.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Red"], bsdf.inputs["Metallic"])

    inv_rough = _math(nt, "SUBTRACT", 1.0, ms_node.outputs["Alpha"], (-300, -640), clamp=True)
    nt.links.new(inv_rough, bsdf.inputs["Roughness"])

    if "emission" in paths:
        bsdf.inputs["Emission Strength"].default_value = 2.5

    return mat


# ---------------------------------------------------------------------------
# Gate 0 Audits & Verification Renders
# ---------------------------------------------------------------------------
def run_material_audits(baked_mats: dict[str, bpy.types.Material]) -> dict:
    """Run bx_materials.audit_material() and bx_materials.value_report() on every material."""
    report: dict = {"materials": {}, "all_passed": True}
    for mat_id, mat in baked_mats.items():
        issues = M.audit_material(mat)
        errors = [msg for sev, msg in issues if sev == "error"]
        warns = [msg for sev, msg in issues if sev == "warn"]

        # Create clean 1x1 planar swatch facing camera for value_report (covers full UV [0..1])
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new(UV_TEX_NAME)
        verts = (
            bm.verts.new((-1.0, 0.0, 0.0)),
            bm.verts.new((1.0, 0.0, 0.0)),
            bm.verts.new((1.0, 0.0, 2.0)),
            bm.verts.new((-1.0, 0.0, 2.0)),
        )
        face = bm.faces.new(verts)
        for loop, uv_co in zip(face.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            loop[uv_layer].uv = uv_co
        mesh = bpy.data.meshes.new(f"_audit_{mat_id}")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(f"_audit_{mat_id}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        try:
            vr = M.value_report([obj], res=256, views=("front",), engine="CYCLES")
        finally:
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.meshes.remove(mesh)

        extra_problems = list(vr.get("problems", []))
        if vr.get("roughness_std", 0.0) < 0.02:
            extra_problems.append(f"roughness_std {vr.get('roughness_std')} < 0.02")
        if vr.get("metallic_grey_fraction", 0.0) > 0.01:
            extra_problems.append(f"metallic_grey_fraction {vr.get('metallic_grey_fraction')} > 0.01")

        passed = (len(errors) == 0) and (len(extra_problems) == 0)
        if not passed:
            report["all_passed"] = False

        report["materials"][mat_id] = {
            "passed": passed,
            "audit_errors": errors,
            "audit_warnings": warns,
            "value_report": vr,
            "extra_problems": extra_problems,
        }
        print(
            f"[WP0] Audit {mat_id}: pass={passed} errors={len(errors)} "
            f"problems={len(extra_problems)} rough_std={vr.get('roughness_std')} "
            f"met_grey={vr.get('metallic_grey_fraction')}",
            flush=True,
        )
    return report


def render_gate0_materials_sheet(baked_mats: dict[str, bpy.types.Material]) -> Path:
    """Render bx_materials.preview() (studio + roughness x EEVEE + Cycles) for all 7 materials."""
    out_path = RENDERS_DIR / "gate_00_materials.png"
    with tempfile.TemporaryDirectory() as tmp:
        per_mat_paths = []
        per_mat_labels = []
        for mat_id in ALL_MATERIALS:
            mat = baked_mats[mat_id]
            sheet = M.preview(
                mat,
                tmp,
                engines=("BLENDER_EEVEE", "CYCLES"),
                rigs=("studio", "roughness"),
                res=256,
                view="threequarter",
                samples=32,
                view_transform="AgX",
                tag=mat_id,
            )
            per_mat_paths.append(sheet)
            per_mat_labels.append(mat_id)
        # Stack 7 sheets into a 4x2 contact grid (last slot blank via duplicate-free custom tiling)
        imgs = [bpy.data.images.load(p) for p in per_mat_paths]
        try:
            w, h = imgs[0].size
            cols, rows = 2, 4
            pad = 12
            canvas_w = cols * w + (cols + 1) * pad
            canvas_h = rows * h + (rows + 1) * pad
            canvas = np.full((canvas_h, canvas_w, 3), 28, dtype=np.uint8)
            for i, img in enumerate(imgs):
                arr = linear_to_u8(read_image_rgba(img)[..., :3])
                # Note: preview PNGs are already sRGB; read_image_rgba on sRGB image returns linear in Blender?
                # Wait: bpy Image.pixels returns raw stored byte values for byte PNGs (already sRGB encoded)!
                r_idx = i // cols
                c_idx = i % cols
                y0 = pad + r_idx * (h + pad)
                x0 = pad + c_idx * (w + pad)
                canvas[y0:y0 + h, x0:x0 + w] = arr
            write_png(out_path, canvas)
        finally:
            for img in imgs:
                bpy.data.images.remove(img)
    return out_path


def render_gate0_trim_atlas_unlit(trim_paths: dict[str, Path]) -> Path:
    """Assemble unlit high-res diagnostic sheet of MAT_TrimAtlas_Barco maps."""
    out_path = RENDERS_DIR / "gate_00_trim_atlas_unlit.png"

    def load_u8_rgb(p: Path, is_rgba_alpha: bool = False, is_rgba_r: bool = False) -> np.ndarray:
        img = bpy.data.images.load(str(p), check_existing=False)
        img.colorspace_settings.name = "Non-Color"
        try:
            arr = read_image_rgba(img)
            if is_rgba_alpha:
                g = linear_to_u8(arr[..., 3])
                return np.stack([g, g, g], axis=-1)
            if is_rgba_r:
                g = linear_to_u8(arr[..., 0])
                return np.stack([g, g, g], axis=-1)
            return linear_to_u8(arr[..., :3])
        finally:
            bpy.data.images.remove(img)

    alb = load_u8_rgb(trim_paths["albedo"])
    nrm = load_u8_rgb(trim_paths["normal"])
    ao = load_u8_rgb(trim_paths["ao"])
    met = load_u8_rgb(trim_paths["metallic_smoothness"], is_rgba_r=True)
    smt = load_u8_rgb(trim_paths["metallic_smoothness"], is_rgba_alpha=True)
    emi = load_u8_rgb(trim_paths["emission"])

    # Downsample 2048 -> 1024 for main Albedo and 512 for the 5 auxiliary data maps
    alb_s = alb[::2, ::2]         # 1024x1024
    aux = [x[::4, ::4] for x in (nrm, met, smt, ao, emi)]  # each 512x512

    pad = 16
    # Layout: Left 1024x1024 Albedo, Right 2x2 (Normal, AO / Metallic, Smoothness) + bottom row Emission strip
    canvas_w = pad + 1024 + pad + 512 + pad + 512 + pad
    canvas_h = pad + 1024 + pad
    canvas = np.full((canvas_h, canvas_w, 3), 24, dtype=np.uint8)

    # Left: Albedo 1024x1024
    canvas[pad:pad + 1024, pad:pad + 1024] = alb_s
    # Draw subtle 1px cell guide lines on Albedo? No, keep Albedo pristine!
    # Right column 1 (x = pad + 1024 + pad)
    rx1 = pad + 1024 + pad
    rx2 = rx1 + 512 + pad
    # Fit 504x504 panels cleanly in 1024 height (504 + 16 + 504 = 1024)
    aux_504 = [a[:504, :504] for a in aux]
    canvas[pad:pad + 504, rx1:rx1 + 504] = aux_504[0]         # Normal
    canvas[pad:pad + 504, rx2:rx2 + 504] = aux_504[2]         # Smoothness (1-Roughness)
    canvas[pad + 520:pad + 1024, rx1:rx1 + 504] = aux_504[3]  # AO
    # Split bottom-right 504x504 into left Metallic (244x244) and right Emission (244x244) centered cleanly
    met_sq = aux[1][::2, ::2][:244, :244]
    emi_sq = aux[4][::2, ::2][:244, :244]
    y_mid = pad + 520 + 130
    canvas[y_mid:y_mid + 244, rx2:rx2 + 244] = met_sq
    canvas[y_mid:y_mid + 244, rx2 + 260:rx2 + 504] = emi_sq

    write_png(out_path, canvas)
    return out_path


def render_gate0_tiling_check(baked_mats: dict[str, bpy.types.Material]) -> Path:
    """Render 3x3 tiled panels of all 6 tileable materials under grazing golden sun light."""
    out_path = RENDERS_DIR / "gate_00_tiling_check.png"
    sc = bpy.data.scenes.new("Gate0_Tiling")
    prev_scene = bpy.context.window.scene if bpy.context.window else None
    if bpy.context.window:
        bpy.context.window.scene = sc
    try:
        configure_cycles_device(sc, prefer_metal=True)
        sc.cycles.samples = 48
        sc.cycles.use_denoising = True
        sc.render.resolution_x = 1536
        sc.render.resolution_y = 1024
        sc.render.image_settings.file_format = "PNG"
        setup_golden_hour_rig(sc, include_haze=False)

        # Lay out 6 panels (3 cols x 2 rows), each 12m x 12m with 3x3 UV tiling
        panel_size = 12.0
        gap = 1.2
        objs = []
        for idx, mat_id in enumerate(TILEABLE_MATERIALS):
            col = idx % 3
            row = idx // 3
            cx = (col - 1.0) * (panel_size + gap)
            cy = (0.5 - row) * (panel_size + gap)
            bm = bmesh.new()
            uv_layer = bm.loops.layers.uv.new(UV_TEX_NAME)
            half = panel_size * 0.5
            verts = (
                bm.verts.new((cx - half, cy - half, 0.0)),
                bm.verts.new((cx + half, cy - half, 0.0)),
                bm.verts.new((cx + half, cy + half, 0.0)),
                bm.verts.new((cx - half, cy + half, 0.0)),
            )
            face = bm.faces.new(verts)
            for loop, uv_co in zip(face.loops, ((0.0, 0.0), (3.0, 0.0), (3.0, 3.0), (0.0, 3.0))):
                loop[uv_layer].uv = uv_co
            mesh = bpy.data.meshes.new(f"TilePanel_{mat_id}")
            bm.to_mesh(mesh)
            bm.free()
            mesh.materials.append(baked_mats[mat_id])
            obj = bpy.data.objects.new(f"TilePanel_{mat_id}", mesh)
            sc.collection.objects.link(obj)
            objs.append(obj)

        # Low-angle diagonal camera so specular/bump seams catch grazing golden sun
        cam = create_camera(sc, "TilingCam", pos=(0.0, -28.0, 26.0), target=(0.0, -0.5, 0.0), fov_deg=60.0)
        sc.camera = cam
        sc.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True, scene=sc.name)
    finally:
        if bpy.context.window:
            bpy.context.window.scene = prev_scene
        bpy.data.scenes.remove(sc)
    return out_path


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    ensure_output_dirs()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    device = configure_cycles_device(scene, prefer_metal=True)
    print(f"[WP0] Cycles bake device: {device}", flush=True)

    # 1. Build & bake 6 seamless tileable materials (1024x1024)
    tile_builders = [
        (MAT_TEAK, build_src_teak),
        (MAT_STUCCO_CREAM, build_src_stucco_cream),
        (MAT_STUCCO_TEAL, build_src_stucco_teal),
        (MAT_TERRACOTTA, build_src_terracotta),
        (MAT_TIMBER, build_src_timber),
        (MAT_METAL, build_src_metal_industrial),
    ]
    all_paths: dict[str, dict[str, Path]] = {}
    temp_objs: list[bpy.types.Object] = []
    temp_mats: list[bpy.types.Material] = []

    for mat_id, builder in tile_builders:
        src_mat = builder()
        plane = _make_single_quad_bake_plane(f"BakePlane_{mat_id}", src_mat)
        all_paths[mat_id] = bake_material_set(
            mat_id, plane, [src_mat], res=TILE_TEX_RES, bake_emission=False, margin=0
        )
        temp_objs.append(plane)
        temp_mats.append(src_mat)

    # 2. Build & bake MAT_TrimAtlas_Barco (2048x2048, 13 sub-quads)
    trim_cells = build_trim_submaterials()
    trim_plane = _make_trim_atlas_bake_plane(trim_cells)
    trim_src_mats = [m for _, _, m in trim_cells]
    all_paths[MAT_TRIM] = bake_material_set(
        MAT_TRIM, trim_plane, trim_src_mats, res=TRIM_ATLAS_RES, bake_emission=True, margin=16
    )
    temp_objs.append(trim_plane)
    temp_mats.extend(trim_src_mats)

    # Remove temporary bake geometry and source procedural materials before reconstructing
    for obj in temp_objs:
        mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for m in temp_mats:
        bpy.data.materials.remove(m, do_unlink=True)
    for ng in list(bpy.data.node_groups):
        if ng.name.startswith("BX_Seamless"):
            bpy.data.node_groups.remove(ng, do_unlink=True)

    # 3. Reconstruct all 7 runtime PBR materials from baked PNGs via bx_materials.pbr_from_textures()
    baked_mats: dict[str, bpy.types.Material] = {}
    for mat_id in ALL_MATERIALS:
        mat = reconstruct_baked_material(mat_id, all_paths[mat_id])
        mat.use_fake_user = True
        baked_mats[mat_id] = mat

    # Save master materials.blend (keep relative paths clean after save)
    MATERIALS_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(MATERIALS_BLEND))
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(MATERIALS_BLEND))
    print(f"[WP0] Saved {MATERIALS_BLEND}", flush=True)

    # 4. Run mandatory bx_materials audits & value_report
    audit_report = run_material_audits(baked_mats)
    png_files = sorted(TEXTURES_DIR.glob("*.png"))
    total_tex_bytes = sum(p.stat().st_size for p in png_files)
    audit_report["device"] = device
    audit_report["texture_count"] = len(png_files)
    audit_report["texture_total_bytes"] = total_tex_bytes
    audit_report["texture_total_mib"] = round(total_tex_bytes / (1024 * 1024), 2)

    report_path = REPORTS_DIR / "gate_00_materials_report.json"
    report_path.write_text(json.dumps(audit_report, indent=2), encoding="utf-8")

    # 5. Render Gate 0 verification PNGs
    print("[WP0] Rendering gate_00_materials.png...", flush=True)
    render_gate0_materials_sheet(baked_mats)
    print("[WP0] Rendering gate_00_trim_atlas_unlit.png...", flush=True)
    render_gate0_trim_atlas_unlit(all_paths[MAT_TRIM])
    print("[WP0] Rendering gate_00_tiling_check.png...", flush=True)
    render_gate0_tiling_check(baked_mats)

    summary = {
        "gate": "gate_00",
        "device": device,
        "all_passed": audit_report["all_passed"],
        "texture_count": len(png_files),
        "texture_total_mib": audit_report["texture_total_mib"],
        "report": str(report_path),
    }
    print("WP0_RESULT=" + json.dumps(summary), flush=True)
    if not audit_report["all_passed"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
