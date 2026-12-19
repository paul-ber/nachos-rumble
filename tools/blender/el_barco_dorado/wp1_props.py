"""WP1: Playable Props and Shared Cover Kit (11 assets; first 5 = Gate 1 Pilot)."""

from __future__ import annotations

import argparse
import json
import math
import sys
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from config import (  # noqa: E402
    MAT_METAL,
    MAT_STUCCO_CREAM,
    MAT_STUCCO_TEAL,
    MAT_TEAK,
    MAT_TERRACOTTA,
    MAT_TIMBER,
    MAT_TRIM,
    MESHES_DIR,
    MASTERS_DIR,
    RENDERS_DIR,
    REPORTS_DIR,
    UV_TEX_NAME,
    ensure_output_dirs,
    ensure_skill_paths,
    hex_to_linear,
    trim_cell_inner,
)
from lib.export_utils import (  # noqa: E402
    append_shared_materials,
    audit_and_export_unity_fbx,
    configure_cycles_device,
)
from lib.lighting_rig import create_camera, setup_golden_hour_rig  # noqa: E402
from lib.mesh_utils import (  # noqa: E402
    add_box,
    add_box_bounds,
    clear_scene,
    ensure_uv_layers,
    make_ubx_collider,
    make_ucx_convex_collider,
)
from lib.uv_utils import (  # noqa: E402
    build_lightmap_uvs,
    map_faces_to_trim_cell,
    project_box_world_uv,
)

ensure_skill_paths()
import bx_hardsurface as HS  # noqa: E402
import bx_review as R  # noqa: E402

PROPS_OUT_DIR = MESHES_DIR / "Props"
PILOT_IDS = (
    "prop_bar_kiosk",
    "prop_crate_large",
    "prop_crate_small",
    "prop_mezcal_barrel",
    "prop_agave_planter",
)


# ---------------------------------------------------------------------------
# Local BMesh UV & Shading Helpers
# ---------------------------------------------------------------------------
def _set_uv_rect(bm: bmesh.types.BMesh, faces, u0: float, u1: float, v0: float, v1: float, axis: str = "auto", rot90: bool = False) -> None:
    uv_layer = bm.loops.layers.uv.get(UV_TEX_NAME) or bm.loops.layers.uv.new(UV_TEX_NAME)
    du, dv = u1 - u0, v1 - v0
    for face in faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        pts = []
        for loop in face.loops:
            co = loop.vert.co
            if axis == "xy" or (axis == "auto" and az >= ax and az >= ay):
                p = (co.x, co.y)
            elif axis == "xz" or (axis == "auto" and ay >= ax):
                p = (co.x, co.z)
            else:
                p = (co.y, co.z)
            if rot90:
                p = (p[1], p[0])
            pts.append(p)
        min_a = min(p[0] for p in pts)
        max_a = max(p[0] for p in pts)
        min_b = min(p[1] for p in pts)
        max_b = max(p[1] for p in pts)
        span_a = max(max_a - min_a, 1e-6)
        span_b = max(max_b - min_b, 1e-6)
        for loop, (pa, pb) in zip(face.loops, pts):
            loop[uv_layer].uv = (u0 + ((pa - min_a) / span_a) * du, v0 + ((pb - min_b) / span_b) * dv)


def _map_solid_swatch(bm: bmesh.types.BMesh, faces, u_center: float, v_center: float, radius: float = 0.008) -> None:
    """Map faces onto a tiny uniform color patch inside MAT_TrimAtlas_Barco."""
    uv_layer = bm.loops.layers.uv.get(UV_TEX_NAME) or bm.loops.layers.uv.new(UV_TEX_NAME)
    for face in faces:
        for idx, loop in enumerate(face.loops):
            ang = (idx / max(len(face.loops), 3)) * 2.0 * math.pi
            loop[uv_layer].uv = (u_center + math.cos(ang) * radius, v_center + math.sin(ang) * radius)


def _finalize_prop_mesh(
    name: str,
    bm: bmesh.types.BMesh,
    materials: list[bpy.types.Material],
    sharp_deg: float = 34.0,
) -> bpy.types.Object:
    """Finalize BMesh into a smooth-shaded, sharp-split, WeightedNormal + Triangulate game mesh."""
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ensure_uv_layers(mesh)
    for mat in materials:
        mesh.materials.append(mat)
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(sharp_deg))

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    build_lightmap_uvs(obj, margin=0.02)

    wn = obj.modifiers.new("BX_WeightedNormal", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    wn.weight = 50
    tri = obj.modifiers.new("BX_Triangulate", "TRIANGULATE")
    tri.quad_method = "BEAUTY"
    tri.keep_custom_normals = True
    HS.order_stack(obj, pin=True)
    return obj


def _add_prism_ring_loft(
    bm: bmesh.types.BMesh,
    rings: list[tuple[float, float]],
    segments: int,
    mat_index: int = 0,
    cap_bottom: bool = True,
    cap_top: bool = True,
    z_cap_top: float | None = None,
    r_cap_top: float | None = None,
) -> tuple[list[list[bmesh.types.BMFace]], bmesh.types.BMFace | None, bmesh.types.BMFace | None]:
    """Loft a closed N-sided faceted vessel from [(z, radius), ...] rings.

    Returns (band_faces_per_segment, bottom_face, top_face).
    """
    vert_rings: list[list[bmesh.types.BMVert]] = []
    for z, rad in rings:
        ring = []
        for i in range(segments):
            ang = (i + 0.5) * (2.0 * math.pi / segments)
            ring.append(bm.verts.new((math.cos(ang) * rad, math.sin(ang) * rad, z)))
        vert_rings.append(ring)

    bands: list[list[bmesh.types.BMFace]] = []
    for r_idx in range(len(vert_rings) - 1):
        r0 = vert_rings[r_idx]
        r1 = vert_rings[r_idx + 1]
        band_faces = []
        for i in range(segments):
            j = (i + 1) % segments
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            f.material_index = mat_index
            band_faces.append(f)
        bands.append(band_faces)

    bot_face = None
    if cap_bottom:
        bot_face = bm.faces.new(list(reversed(vert_rings[0])))
        bot_face.material_index = mat_index

    top_face = None
    if cap_top:
        if z_cap_top is not None and r_cap_top is not None:
            inner_lip = []
            inner_floor = []
            z_top_rim = rings[-1][0]
            for i in range(segments):
                ang = (i + 0.5) * (2.0 * math.pi / segments)
                inner_lip.append(bm.verts.new((math.cos(ang) * r_cap_top, math.sin(ang) * r_cap_top, z_top_rim)))
                inner_floor.append(bm.verts.new((math.cos(ang) * r_cap_top, math.sin(ang) * r_cap_top, z_cap_top)))
            rim_band = []
            inner_wall = []
            for i in range(segments):
                j = (i + 1) % segments
                f1 = bm.faces.new((vert_rings[-1][i], vert_rings[-1][j], inner_lip[j], inner_lip[i]))
                f1.material_index = mat_index
                rim_band.append(f1)
                f2 = bm.faces.new((inner_lip[i], inner_lip[j], inner_floor[j], inner_floor[i]))
                f2.material_index = mat_index
                inner_wall.append(f2)
            bands.append(rim_band)
            bands.append(inner_wall)
            top_face = bm.faces.new(inner_floor)
            top_face.material_index = mat_index
        else:
            top_face = bm.faces.new(vert_rings[-1])
            top_face.material_index = mat_index

    return bands, bot_face, top_face


# ---------------------------------------------------------------------------
# PILOT 1: prop_bar_kiosk (7.00 x 3.00 x 3.20m, matches ref04_bar_kiosk_isolated)
# ---------------------------------------------------------------------------
def build_prop_bar_kiosk(mats: dict[str, bpy.types.Material]) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_TIMBER], mats[MAT_STUCCO_CREAM], mats[MAT_TRIM]]
    M_TIMB, M_CREAM, M_TRIM = 0, 1, 2

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new(UV_TEX_NAME)

    # 1. Counter base walls (6.40m x 2.20m x 1.02m, open bartender well inside, zero z-fighting)
    # 4 sturdy closed wall boxes meeting cleanly at corners
    wall_t = 0.34
    h_base = 1.02
    # South (front) & North (back) full-length counter walls (Z starts 2mm above post feet -> zero coplanar overlap)
    south_wall = add_box_bounds(bm, -3.20, 3.20, -1.10, -1.10 + wall_t, 0.002, h_base, M_TIMB)
    north_wall = add_box_bounds(bm, -3.20, 3.20, 1.10 - wall_t, 1.10, 0.002, h_base, M_TIMB)
    # East & West short side walls stepped in Z and X to penetrate cleanly with zero coplanar overlap
    west_wall = add_box_bounds(bm, -3.196, -3.20 + wall_t, -1.10 + wall_t - 0.015, 1.10 - wall_t + 0.015, 0.005, h_base - 0.003, M_TIMB)
    east_wall = add_box_bounds(bm, 3.20 - wall_t, 3.196, -1.10 + wall_t - 0.015, 1.10 - wall_t + 0.015, 0.005, h_base - 0.003, M_TIMB)
    # Bartender well interior floor slab (Z: 0.008..0.06, connects to walls with zero coplanar Z)
    well_floor = add_box_bounds(bm, -2.90, 2.90, -0.80, 0.80, 0.008, 0.06, M_TIMB)
    project_box_world_uv(bm, south_wall + north_wall + west_wall + east_wall + well_floor)

    # Map the 4 exterior counter skirt faces to 2A_triangle_band (exact ref04 diamond pattern)
    u0_2a, u1_2a, v0_2a, v1_2a = trim_cell_inner("2A_triangle_band", pad_px=8)
    for f in south_wall:
        if f.normal.y < -0.9:
            f.material_index = M_TRIM
            _set_uv_rect(bm, [f], u0_2a, u1_2a, v0_2a, v1_2a, axis="xz")
    for f in north_wall:
        if f.normal.y > 0.9:
            f.material_index = M_TRIM
            _set_uv_rect(bm, [f], u0_2a, u1_2a, v0_2a, v1_2a, axis="xz")
    # Short sides span ~3/8 of the 8-diamond strip so diamonds keep identical physical proportion
    u_short_end = u0_2a + (u1_2a - u0_2a) * (3.0 / 8.0)
    for f in west_wall + south_wall + north_wall:
        if f.normal.x < -0.9 and f.calc_center_median().x < -3.1:
            f.material_index = M_TRIM
            _set_uv_rect(bm, [f], u0_2a, u_short_end, v0_2a, v1_2a, axis="yz")
    for f in east_wall + south_wall + north_wall:
        if f.normal.x > 0.9 and f.calc_center_median().x > 3.1:
            f.material_index = M_TRIM
            _set_uv_rect(bm, [f], u0_2a, u_short_end, v0_2a, v1_2a, axis="yz")

    # 2. Thick overhanging weathered timber counter top (Z: 1.015..1.10m, exact 1.10m waist cover; East/West stepped 3mm)
    ct_s = add_box_bounds(bm, -3.34, 3.34, -1.24, -0.68, 1.015, 1.10, M_TIMB)
    ct_n = add_box_bounds(bm, -3.34, 3.34, 0.68, 1.24, 1.015, 1.10, M_TIMB)
    ct_w = add_box_bounds(bm, -3.337, -2.76, -0.70, 0.70, 1.018, 1.097, M_TIMB)
    ct_e = add_box_bounds(bm, 2.76, 3.337, -0.70, 0.70, 1.018, 1.097, M_TIMB)
    project_box_world_uv(bm, ct_s + ct_n + ct_w + ct_e)

    # 3. Four corner timber posts (Z: 0.0..2.62m so tops penetrate roof soffit cleanly!) + 8 diagonal knee braces
    post_xs = (-3.18, 3.18)
    post_ys = (-1.08, 1.08)
    timber_parts = []
    for px in post_xs:
        for py in post_ys:
            timber_parts += add_box(bm, (px, py, 1.31), (0.20, 0.20, 2.62), M_TIMB)
            sx = -1.0 if px > 0 else 1.0
            sy = -1.0 if py > 0 else 1.0
            # Diagonal knee brace along X toward center (penetrating post & upper header cleanly)
            timber_parts += add_box(
                bm,
                (px + sx * 0.28, py, 2.18),
                (0.60, 0.11, 0.11),
                M_TIMB,
                rot_euler=(0.0, sx * math.radians(-42.0), 0.0),
            )
            # Diagonal knee brace along Y toward center
            timber_parts += add_box(
                bm,
                (px, py + sy * 0.26, 2.18),
                (0.11, 0.56, 0.11),
                M_TIMB,
                rot_euler=(sy * math.radians(42.0), 0.0, 0.0),
            )

    # Upper eave header beams linking the 4 corner posts and supporting roof soffit (Z: 2.38..2.54m, East/West stepped 3mm)
    timber_parts += add_box_bounds(bm, -3.26, 3.26, -1.14, -1.02, 2.38, 2.54, M_TIMB)
    timber_parts += add_box_bounds(bm, -3.26, 3.26, 1.02, 1.14, 2.38, 2.54, M_TIMB)
    timber_parts += add_box_bounds(bm, -3.24, -3.12, -1.06, 1.06, 2.383, 2.537, M_TIMB)
    timber_parts += add_box_bounds(bm, 3.12, 3.24, -1.06, 1.06, 2.383, 2.537, M_TIMB)

    # 4. Central back-bar double shelf rack inside well + 9 faceted mezcal bottles (matches ref04)
    # Uprights stand on well_floor (Z: 0.04..1.66)
    timber_parts += add_box_bounds(bm, -1.68, -1.58, 0.12, 0.56, 0.03, 1.65, M_TIMB)
    timber_parts += add_box_bounds(bm, 1.58, 1.68, 0.12, 0.56, 0.03, 1.65, M_TIMB)
    timber_parts += add_box_bounds(bm, -1.61, 1.61, 0.48, 0.545, 0.035, 1.62, M_TIMB)  # back panel
    timber_parts += add_box_bounds(bm, -1.63, 1.63, 0.10, 0.51, 1.18, 1.24, M_TIMB)   # lower shelf
    timber_parts += add_box_bounds(bm, -1.74, 1.74, 0.08, 0.58, 1.62, 1.68, M_TIMB)   # upper shelf
    project_box_world_uv(bm, timber_parts)

    # 9 stylized low-poly faceted bottles (5 on lower shelf Z=1.235, 4 on upper shelf Z=1.665)
    # Clean interior swatch centers inside MAT_TrimAtlas_Barco:
    swatch_coords = [
        (0.58, 0.88),  # dusty teal
        (0.10, 0.88),  # terracotta red
        (0.20, 0.88),  # warm cream
        (0.84, 0.12),  # olive green
        (0.25, 0.12),  # amber honey
    ]
    bottles_spec = [
        # (x, y, z_base, w, h, swatch_idx)
        (-1.18, 0.28, 1.230, 0.11, 0.28, 2),
        (-0.62, 0.29, 1.230, 0.12, 0.30, 0),
        (-0.04, 0.28, 1.230, 0.11, 0.29, 3),
        (0.54, 0.29, 1.230, 0.11, 0.31, 1),
        (1.12, 0.28, 1.230, 0.10, 0.27, 4),
        (-0.98, 0.30, 1.670, 0.11, 0.29, 1),
        (-0.36, 0.31, 1.670, 0.12, 0.33, 0),
        (0.32, 0.29, 1.670, 0.10, 0.25, 4),
        (0.96, 0.30, 1.670, 0.11, 0.32, 1),
    ]
    for bx, by, bz, bw, bh, s_idx in bottles_spec:
        body_h = bh * 0.68
        neck_h = bh * 0.32
        f_body = add_box(bm, (bx, by, bz + body_h * 0.5), (bw, bw, body_h), M_TRIM)
        f_neck = add_box(bm, (bx, by, bz + body_h + neck_h * 0.5 - 0.005), (bw * 0.44, bw * 0.44, neck_h + 0.01), M_TRIM)
        su, sv = swatch_coords[s_idx]
        _map_solid_swatch(bm, f_body + f_neck, su, sv, radius=0.006)

    # 5. Hipped Pavilion Canopy Roof (7.00 x 3.00m, eave Z=2.35m, peak Z=3.16m + ridge cap to 3.20m)
    eave_x, eave_y, z_eave = 3.50, 1.50, 2.35
    ridge_x, z_peak = 2.00, 3.16
    thick = 0.07

    # Closed solid hipped roof shell (top 4 sloped planes + bottom 4 soffit planes + vertical eave rim)
    top_eave = [
        bm.verts.new((-eave_x, -eave_y, z_eave + thick)),
        bm.verts.new((eave_x, -eave_y, z_eave + thick)),
        bm.verts.new((eave_x, eave_y, z_eave + thick)),
        bm.verts.new((-eave_x, eave_y, z_eave + thick)),
    ]
    bot_eave = [
        bm.verts.new((-eave_x, -eave_y, z_eave)),
        bm.verts.new((eave_x, -eave_y, z_eave)),
        bm.verts.new((eave_x, eave_y, z_eave)),
        bm.verts.new((-eave_x, eave_y, z_eave)),
    ]
    top_ridge = [
        bm.verts.new((-ridge_x, 0.0, z_peak)),
        bm.verts.new((ridge_x, 0.0, z_peak)),
    ]
    bot_ridge = [
        bm.verts.new((-ridge_x, 0.0, z_peak - thick)),
        bm.verts.new((ridge_x, 0.0, z_peak - thick)),
    ]

    # Top canopy slopes (South, North, West, East)
    f_south = bm.faces.new((top_eave[0], top_eave[1], top_ridge[1], top_ridge[0]))
    f_north = bm.faces.new((top_eave[2], top_eave[3], top_ridge[0], top_ridge[1]))
    f_west = bm.faces.new((top_eave[3], top_eave[0], top_ridge[0]))
    f_east = bm.faces.new((top_eave[1], top_eave[2], top_ridge[1]))
    # Bottom soffit slopes (reversed winding)
    fb_south = bm.faces.new((bot_eave[1], bot_eave[0], bot_ridge[0], bot_ridge[1]))
    fb_north = bm.faces.new((bot_eave[3], bot_eave[2], bot_ridge[1], bot_ridge[0]))
    fb_west = bm.faces.new((bot_eave[0], bot_eave[3], bot_ridge[0]))
    fb_east = bm.faces.new((bot_eave[2], bot_eave[1], bot_ridge[1]))
    # Perimeter eave rim quads closing top & bottom
    rim_faces = []
    for i in range(4):
        j = (i + 1) % 4
        rf = bm.faces.new((bot_eave[i], bot_eave[j], top_eave[j], top_eave[i]))
        rf.material_index = M_TIMB
        rim_faces.append(rf)
    project_box_world_uv(bm, rim_faces)

    # Map roof canopy top & underside cleanly to 1B_canopy_tricolor (stripes running down slope!)
    u0_1b, u1_1b, v0_1b, v1_1b = trim_cell_inner("1B_canopy_tricolor", pad_px=8)
    v_roof_min = v0_1b + (v1_1b - v0_1b) * 0.22  # above valance seam line
    for f in (f_south, f_north, fb_south, fb_north):
        f.material_index = M_TRIM
        for loop in f.loops:
            co = loop.vert.co
            lu = (co.x + eave_x) / (2.0 * eave_x)
            lv = (co.z - z_eave) / max(z_peak - z_eave, 1e-4)
            loop[uv_layer].uv = (u0_1b + lu * (u1_1b - u0_1b), v_roof_min + lv * (v1_1b - v_roof_min))
    u_side_span = (u1_1b - u0_1b) * 0.45
    for f in (f_west, f_east, fb_west, fb_east):
        f.material_index = M_TRIM
        for loop in f.loops:
            co = loop.vert.co
            lu = (co.y + eave_y) / (2.0 * eave_y)
            lv = (co.z - z_eave) / max(z_peak - z_eave, 1e-4)
            loop[uv_layer].uv = (u0_1b + lu * u_side_span, v_roof_min + lv * (v1_1b - v_roof_min))

    # Timber ridge beam cap (Z: 3.13..3.20m) + 4 hip timber rafters + outer eave fascia trim
    roof_trim = []
    roof_trim += add_box(bm, (0.0, 0.0, 3.165), (4.16, 0.22, 0.07), M_TIMB)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            p_start = Vector((sx * ridge_x, 0.0, z_peak - 0.01))
            p_end = Vector((sx * eave_x, sy * eave_y, z_eave + thick))
            mid = (p_start + p_end) * 0.5
            vec = p_end - p_start
            rot = vec.to_track_quat("X", "Z").to_euler()
            roof_trim += add_box(bm, mid, (vec.length + 0.04, 0.10, 0.09), M_TIMB, rot_euler=rot)
    # Two center slope rafters matching ref04
    for sx in (-1.15, 1.15):
        for sy in (-1.0, 1.0):
            p_start = Vector((sx, 0.0, z_peak - 0.01))
            p_end = Vector((sx, sy * eave_y, z_eave + thick))
            mid = (p_start + p_end) * 0.5
            vec = p_end - p_start
            rot = vec.to_track_quat("X", "Z").to_euler()
            roof_trim += add_box(bm, mid, (vec.length + 0.02, 0.08, 0.07), M_TIMB, rot_euler=rot)
    project_box_world_uv(bm, roof_trim)

    # 6. Hanging tri-color scalloped valance fringe around all 4 eaves (Z: 2.13..2.36m, matches ref04)
    u0_v, u1_v, v0_v, v1_v = trim_cell_inner("1B_canopy_valance", pad_px=4)
    val_h = 0.22
    val_t = 0.032
    # Stepped/scalloped tabs along South & North eaves (9 stripe tabs across 6.90m)
    n_tabs_x = 9
    tab_w_x = 6.90 / n_tabs_x
    for sy in (-1.0, 1.0):
        yc = sy * (eave_y - 0.035)
        for i in range(n_tabs_x):
            x0 = -3.45 + i * tab_w_x + 0.008
            x1 = -3.45 + (i + 1) * tab_w_x - 0.008
            drop = val_h if (i % 2 == 0) else val_h * 0.86
            tf = add_box_bounds(bm, x0, x1, yc - val_t * 0.5, yc + val_t * 0.5, z_eave - drop, z_eave + 0.03, M_TRIM)
            tu0 = u0_v + (i / n_tabs_x) * (u1_v - u0_v)
            tu1 = u0_v + ((i + 1) / n_tabs_x) * (u1_v - u0_v)
            _set_uv_rect(bm, tf, tu0, tu1, v0_v, v1_v, axis="xz")
    # Short East & West valance tabs (4 tabs across 2.86m)
    n_tabs_y = 4
    tab_w_y = 2.86 / n_tabs_y
    for sx in (-1.0, 1.0):
        xc = sx * (eave_x - 0.035)
        for i in range(n_tabs_y):
            y0 = -1.43 + i * tab_w_y + 0.008
            y1 = -1.43 + (i + 1) * tab_w_y - 0.008
            drop = val_h if (i % 2 == 0) else val_h * 0.86
            tf = add_box_bounds(bm, xc - val_t * 0.5, xc + val_t * 0.5, y0, y1, z_eave - drop, z_eave + 0.03, M_TRIM)
            tu0 = u0_v + (i / n_tabs_y) * (u1_v - u0_v) * 0.45
            tu1 = u0_v + ((i + 1) / n_tabs_y) * (u1_v - u0_v) * 0.45
            _set_uv_rect(bm, tf, tu0, tu1, v0_v, v1_v, axis="yz")

    obj = _finalize_prop_mesh("prop_bar_kiosk", bm, mat_list, sharp_deg=34.0)
    col0 = make_ubx_collider("UBX_prop_bar_kiosk_00", (0.0, 0.0, 0.55), (6.40, 2.20, 1.10), parent=obj)
    col1 = make_ubx_collider("UBX_prop_bar_kiosk_01", (0.0, 0.0, 2.775), (7.00, 3.00, 0.85), parent=obj)
    return [obj], [col0, col1]


# ---------------------------------------------------------------------------
# PILOT 2 & 3: prop_crate_large (1.2x1.2x1.1m) & prop_crate_small (0.8x0.8x0.7m)
# ---------------------------------------------------------------------------
def _build_framed_crate(
    name: str,
    width: float,
    depth: float,
    height: float,
    x_brace_on_ns: bool,
    mats: dict[str, bpy.types.Material],
) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_TRIM]]
    bm = bmesh.new()
    u0, u1, v0, v1 = trim_cell_inner("4A_crate_wood", pad_px=8)

    hx, hy = width * 0.5, depth * 0.5
    post_w = min(width, depth) * 0.115
    rail_h = height * 0.115
    inset = 0.045

    # 1. Recessed inner plank core (stepped clearly inside outer frame -> zero z-fighting)
    core = add_box(bm, (0.0, 0.0, height * 0.5), (width - 2.0 * inset, depth - 2.0 * inset, height - 0.07), 0)
    for f in core:
        if abs(f.normal.z) > 0.8:
            _set_uv_rect(bm, [f], u0, u1, v0, v1, axis="xy")
        else:
            # Vertical plank lines on crate side panels (matches prop03)
            _set_uv_rect(bm, [f], u0, u1, v0, v1, axis="auto", rot90=True)

    # 2. 4 full-height corner posts defining exact outer bounds (W x D x H)
    posts = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts += add_box(
                bm,
                (sx * (hx - post_w * 0.5), sy * (hy - post_w * 0.5), height * 0.5),
                (post_w, post_w, height),
                0,
            )
    _set_uv_rect(bm, posts, u0, u1, v0, v1, axis="auto", rot90=True)

    # 3. Top & bottom horizontal perimeter frame rails (5mm step from posts -> zero z-fighting)
    rail_t = post_w * 0.86
    span_x = width - 2.0 * post_w + 0.02
    span_y = depth - 2.0 * post_w + 0.02
    rails = []
    for zc in (rail_h * 0.5 + 0.005, height - rail_h * 0.5 - 0.005):
        for sy in (-1.0, 1.0):
            rails += add_box(bm, (0.0, sy * (hy - rail_t * 0.5 - 0.004), zc), (span_x, rail_t, rail_h), 0)
        for sx in (-1.0, 1.0):
            rails += add_box(bm, (sx * (hx - rail_t * 0.5 - 0.004), 0.0, zc), (rail_t, span_y, rail_h), 0)
    _set_uv_rect(bm, rails, u0, u1, v0, v1, axis="auto", rot90=False)

    # 4. Crisp diagonal cross-braces recessed between corner posts & top/bottom rails (matches prop03)
    brace_w = post_w * 0.82
    brace_t = 0.032
    clear_x = width - 2.0 * post_w
    clear_y = depth - 2.0 * post_w
    clear_z = height - 2.0 * rail_h
    diag_len_x = math.hypot(clear_x, clear_z) - 0.04
    diag_ang_x = math.atan2(clear_z, clear_x)
    diag_len_y = math.hypot(clear_y, clear_z) - 0.04
    diag_ang_y = math.atan2(clear_z, clear_y)

    braces = []
    # North & South faces
    for sy in (-1.0, 1.0):
        yc = sy * (hy - inset + brace_t * 0.35)
        braces += add_box(bm, (0.0, yc, height * 0.5), (diag_len_x, brace_t, brace_w), 0, rot_euler=(0.0, diag_ang_x, 0.0))
        if x_brace_on_ns:
            # Second diagonal stepped 4mm inward to form authentic overlapping X-brace with zero coplanar overlap
            braces += add_box(bm, (0.0, yc - sy * 0.008, height * 0.5), (diag_len_x, brace_t * 0.9, brace_w), 0, rot_euler=(0.0, -diag_ang_x, 0.0))
    # East & West faces
    for sx in (-1.0, 1.0):
        xc = sx * (hx - inset + brace_t * 0.35)
        braces += add_box(bm, (xc, 0.0, height * 0.5), (brace_t, diag_len_y, brace_w), 0, rot_euler=(diag_ang_y, 0.0, 0.0))
    _set_uv_rect(bm, braces, u0, u1, v0, v1, axis="auto", rot90=False)

    obj = _finalize_prop_mesh(name, bm, mat_list, sharp_deg=34.0)
    col = make_ubx_collider(f"UBX_{name}_00", (0.0, 0.0, height * 0.5), (width, depth, height), parent=obj)
    return [obj], [col]


def build_prop_crate_large(mats: dict[str, bpy.types.Material]):
    return _build_framed_crate("prop_crate_large", 1.20, 1.20, 1.10, x_brace_on_ns=True, mats=mats)


def build_prop_crate_small(mats: dict[str, bpy.types.Material]):
    return _build_framed_crate("prop_crate_small", 0.80, 0.80, 0.70, x_brace_on_ns=False, mats=mats)


# ---------------------------------------------------------------------------
# PILOT 4: prop_mezcal_barrel (0.72 x 0.72 x 1.05m, matches prop03)
# ---------------------------------------------------------------------------
def build_prop_mezcal_barrel(mats: dict[str, bpy.types.Material]) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_TRIM]]
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new(UV_TEX_NAME)

    segs = 12
    # 12-sided faceted bulged wooden stave barrel (matches prop03 silhouette)
    rings = [
        (0.00, 0.285),
        (0.22, 0.335),
        (0.525, 0.354),
        (0.83, 0.335),
        (1.05, 0.285),
    ]
    bands, bot_face, top_face = _add_prism_ring_loft(
        bm,
        rings,
        segments=segs,
        mat_index=0,
        cap_bottom=True,
        cap_top=True,
        z_cap_top=1.005,
        r_cap_top=0.252,
    )

    # Map barrel staves to 4A_crate_wood rotated 90 deg (vertical stave plank grooves!)
    u0_w, u1_w, v0_w, v1_w = trim_cell_inner("4A_crate_wood", pad_px=8)
    for band_idx, band in enumerate(bands[:4]):
        # Vertical span along U (since 4A planks run horizontally along U -> rotate 90 so grooves are vertical!)
        su0 = u0_w + (band_idx / 4.0) * (u1_w - u0_w)
        su1 = u0_w + ((band_idx + 1) / 4.0) * (u1_w - u0_w)
        for seg_idx, face in enumerate(band):
            # 2 staves per 6-plank strip width
            t0 = (seg_idx % 6) / 6.0
            t1 = ((seg_idx % 6) + 1) / 6.0
            sv0 = v0_w + t0 * (v1_w - v0_w)
            sv1 = v0_w + t1 * (v1_w - v0_w)
            # Face vertex order: (r0[i], r0[j], r1[j], r1[i]) -> bottom-left, bottom-right, top-right, top-left
            uvs = ((su0, sv0), (su0, sv1), (su1, sv1), (su1, sv0))
            for loop, uv_co in zip(face.loops, uvs):
                loop[uv_layer].uv = uv_co
    # Rim & recessed lid wood
    for extra_band in bands[4:]:
        _set_uv_rect(bm, extra_band, u0_w, u1_w, v0_w, v1_w, axis="xy")
    _set_uv_rect(bm, [f for f in (bot_face, top_face) if f is not None], u0_w, u1_w, v0_w, v1_w, axis="xy")

    # Two prominent wide forged iron hoops (lower Z=0.18..0.28, upper Z=0.77..0.87, matches prop03!)
    # Plus thin bottom iron chime band (Z=0.005..0.055)
    u0_i, u1_i, v0_i, v1_i = trim_cell_inner("4B_iron_hoops", pad_px=8)
    hoop_specs = [
        (0.18, 0.285, 0.338, 0.354, 0.305),
        (0.765, 0.87, 0.354, 0.338, 0.305),
    ]
    for z0, z1, r_bot, r_top, r_in in hoop_specs:
        v_bo = []
        v_to = []
        v_bi = []
        v_ti = []
        for i in range(segs):
            ang = (i + 0.5) * (2.0 * math.pi / segs)
            ca, sa = math.cos(ang), math.sin(ang)
            v_bo.append(bm.verts.new((ca * r_bot, sa * r_bot, z0)))
            v_to.append(bm.verts.new((ca * r_top, sa * r_top, z1)))
            v_bi.append(bm.verts.new((ca * r_in, sa * r_in, z0)))
            v_ti.append(bm.verts.new((ca * r_in, sa * r_in, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f_out = bm.faces.new((v_bo[i], v_bo[j], v_to[j], v_to[i]))
            f_top = bm.faces.new((v_to[i], v_to[j], v_ti[j], v_ti[i]))
            f_bot = bm.faces.new((v_bi[i], v_bi[j], v_bo[j], v_bo[i]))
            f_in = bm.faces.new((v_bi[j], v_bi[i], v_ti[i], v_ti[j]))
            for f in (f_out, f_top, f_bot, f_in):
                f.material_index = 0
            # Map outer face to oxidized dark iron body, top chamfer to bare metallic rim
            for loop, uv_co in zip(f_out.loops, ((u0_i, v0_i), (u1_i, v0_i), (u1_i, v0_i + (v1_i - v0_i) * 0.72), (u0_i, v0_i + (v1_i - v0_i) * 0.72))):
                loop[uv_layer].uv = uv_co
            for loop, uv_co in zip(f_top.loops, ((u0_i, v0_i + (v1_i - v0_i) * 0.80), (u1_i, v0_i + (v1_i - v0_i) * 0.80), (u1_i, v1_i), (u0_i, v1_i))):
                loop[uv_layer].uv = uv_co
            for f in (f_bot, f_in):
                for loop, uv_co in zip(f.loops, ((u0_i, v0_i), (u1_i, v0_i), (u1_i, v0_i + (v1_i - v0_i) * 0.3), (u0_i, v0_i + (v1_i - v0_i) * 0.3))):
                    loop[uv_layer].uv = uv_co

    obj = _finalize_prop_mesh("prop_mezcal_barrel", bm, mat_list, sharp_deg=26.0)
    # 12-sided prism collider (24 verts exact)
    col_verts = []
    for z in (0.0, 1.05):
        for i in range(12):
            ang = (i + 0.5) * (2.0 * math.pi / 12)
            col_verts.append((math.cos(ang) * 0.36, math.sin(ang) * 0.36, z))
    col = make_ucx_convex_collider("UCX_prop_mezcal_barrel_00", col_verts, parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# PILOT 5: prop_agave_planter (1.00 x 1.00 x 1.40m, pot 0.80m, matches map03/ref02/prop03)
# ---------------------------------------------------------------------------
def build_prop_agave_planter(mats: dict[str, bpy.types.Material]) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_TRIM], mats[MAT_TERRACOTTA]]
    M_TRIM, M_TERRA = 0, 1

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new(UV_TEX_NAME)

    # 1. 10-sided faceted bulbous terracotta urn (H = 0.80m, chevron band on belly!)
    segs = 10
    rings = [
        (0.00, 0.27),
        (0.28, 0.39),
        (0.50, 0.44),
        (0.68, 0.39),
        (0.71, 0.43),
        (0.80, 0.43),
    ]
    bands, bot_face, top_face = _add_prism_ring_loft(
        bm,
        rings,
        segments=segs,
        mat_index=M_TERRA,
        cap_bottom=True,
        cap_top=True,
        z_cap_top=0.72,
        r_cap_top=0.36,
    )
    # World UV on terracotta foot, upper shoulder, collar rim, and soil
    terra_faces = []
    for b_idx in (0, 3, 4, 5, 6):
        terra_faces.extend(bands[b_idx])
    if bot_face:
        terra_faces.append(bot_face)
    if top_face:
        terra_faces.append(top_face)
    project_box_world_uv(bm, terra_faces)

    # Wrap 2B_chevron_band cleanly around the two middle belly facets (bands 1 & 2, Z=0.28..0.68)
    u0_c, u1_c, v0_c, v1_c = trim_cell_inner("2B_chevron_band", pad_px=8)
    v_mid_c = (v0_c + v1_c) * 0.5
    for band_idx, (bv0, bv1) in ((1, (v0_c, v_mid_c)), (2, (v_mid_c, v1_c))):
        for i, face in enumerate(bands[band_idx]):
            face.material_index = M_TRIM
            su0 = u0_c + (i / segs) * (u1_c - u0_c)
            su1 = u0_c + ((i + 1) / segs) * (u1_c - u0_c)
            for loop, uv_co in zip(face.loops, ((su0, bv0), (su1, bv0), (su1, bv1), (su0, bv1))):
                loop[uv_layer].uv = uv_co

    # 2. 14 crisp angular faceted 3D low-poly agave spears rooted inside soil (Z=0.66..1.40m)
    u0_a, u1_a, v0_a, v1_a = trim_cell_inner("4C_agave_foliage", pad_px=8)
    u_mid_a = (u0_a + u1_a) * 0.5

    def add_agave_blade(yaw: float, tilt_rad: float, length: float, width: float, thick: float, base_r: float) -> None:
        # Closed 8-vert, 12-tri faceted diamond-section spear tapering to a clean tip
        local_pts = [
            Vector((0.0, -width * 0.35, 0.0)),           # 0 base left
            Vector((0.0, width * 0.35, 0.0)),            # 1 base right
            Vector((thick * 0.5, 0.0, 0.0)),             # 2 base front spine
            Vector((-thick * 0.5, 0.0, 0.0)),            # 3 base back spine
            Vector((0.03, -width * 0.5, length * 0.42)), # 4 mid left
            Vector((0.03, width * 0.5, length * 0.42)),  # 5 mid right
            Vector((thick * 0.65, 0.0, length * 0.42)),  # 6 mid front ridge
            Vector((-thick * 0.35, 0.0, length * 0.42)), # 7 mid back ridge
            Vector((0.09, 0.0, length)),                 # 8 sharp spear tip
        ]
        # Root inside soil at Z=0.66
        xform = (
            Matrix.Translation((math.cos(yaw) * base_r, math.sin(yaw) * base_r, 0.66))
            @ Matrix.Rotation(yaw, 4, "Z")
            @ Matrix.Rotation(tilt_rad, 4, "Y")
        )
        vs = [bm.verts.new(xform @ p) for p in local_pts]
        # Base cap (2 tris), lower 4 quads, upper 4 tip tris (all watertight closed manifold)
        v_frac = {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0, 4: 0.46, 5: 0.46, 6: 0.46, 7: 0.46, 8: 1.0}
        u_frac = {0: 0.15, 1: 0.85, 2: 0.50, 3: 0.50, 4: 0.10, 5: 0.90, 6: 0.50, 7: 0.50, 8: 0.50}
        face_defs = [
            (0, 2, 1), (0, 1, 3),            # base closed cap
            (0, 4, 6), (0, 6, 2),            # front-left lower (strictly planar tris)
            (2, 6, 5), (2, 5, 1),            # front-right lower
            (1, 5, 7), (1, 7, 3),            # back-right lower
            (3, 7, 4), (3, 4, 0),            # back-left lower
            (4, 8, 6), (6, 8, 5),            # front upper tip facets
            (5, 8, 7), (7, 8, 4),            # back upper tip facets
        ]
        for fd in face_defs:
            f = bm.faces.new([vs[i] for i in fd])
            f.material_index = M_TRIM
            for loop, vi in zip(f.loops, fd):
                loop[uv_layer].uv = (
                    u0_a + u_frac[vi] * (u1_a - u0_a),
                    v0_a + v_frac[vi] * (v1_a - v0_a),
                )

    # Inner upright rosette (6 tall blades peaking at Z = 1.40m)
    for i in range(6):
        yaw = i * (2.0 * math.pi / 6.0) + 0.18
        add_agave_blade(yaw, tilt_rad=math.radians(16.0), length=0.76, width=0.15, thick=0.085, base_r=0.05)
    # Outer splayed rosette (8 wider blades reaching r = 0.49m, Z = 1.18m)
    for i in range(8):
        yaw = i * (2.0 * math.pi / 8.0) + 0.42
        add_agave_blade(yaw, tilt_rad=math.radians(42.0), length=0.68, width=0.17, thick=0.095, base_r=0.10)

    obj = _finalize_prop_mesh("prop_agave_planter", bm, mat_list, sharp_deg=8.0)
    # 10-sided pot-only collider (20 verts, Z=0.0..0.85m)
    col_verts = []
    for z in (0.0, 0.85):
        for i in range(10):
            ang = (i + 0.5) * (2.0 * math.pi / 10)
            col_verts.append((math.cos(ang) * 0.44, math.sin(ang) * 0.44, z))
    col = make_ucx_convex_collider("UCX_prop_agave_planter_00", col_verts, parent=obj)
    return [obj], [col]




# ---------------------------------------------------------------------------
# WP1 PROP 6: prop_crate_pallet_stack (2.40 x 1.40 x 1.40m, head-glitch cover)
# ---------------------------------------------------------------------------
def build_prop_crate_pallet_stack(mats: dict[str, bpy.types.Material]) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_TRIM]]
    bm = bmesh.new()
    u0, u1, v0, v1 = trim_cell_inner("4A_crate_wood", pad_px=8)

    # 1. Heavy timber cargo pallet base (2.40 x 1.40 x 0.16m)
    pallet_parts = []
    # 3 longitudinal skids resting on Z=0.0..0.11
    for sy in (-0.58, 0.0, 0.58):
        pallet_parts += add_box(bm, (0.0, sy, 0.055), (2.40, 0.14, 0.11), 0)
    # 6 top deck slats spanning Y (-0.70..+0.70) at Z=0.105..0.16 (5mm embed into skids -> zero z-fight)
    for i in range(6):
        xc = -1.00 + i * 0.40
        pallet_parts += add_box(bm, (xc, 0.0, 0.135), (0.28, 1.40, 0.06), 0)
    _set_uv_rect(bm, pallet_parts, u0, u1, v0, v1, axis="xy")

    def add_mini_crate(cx: float, cy: float, z0: float, w: float, d: float, h: float, rot_z: float = 0.0) -> None:
        rot = (0.0, 0.0, rot_z)
        # Main recessed box
        c_faces = add_box(bm, (cx, cy, z0 + h * 0.5), (w - 0.05, d - 0.05, h - 0.04), 0, rot_euler=rot)
        _set_uv_rect(bm, c_faces, u0, u1, v0, v1, axis="auto", rot90=True)
        # Stepped top & bottom horizontal perimeter collars (inset 4mm from corner posts -> zero coplanar overlap)
        rot_m = Matrix.Translation((cx, cy, z0)) @ Matrix.Rotation(rot_z, 4, "Z")
        for bz in (0.055, h - 0.055):
            p1 = rot_m @ Vector((0.0, 0.0, bz))
            f1 = add_box(bm, p1, (w - 0.012, d - 0.012, 0.09), 0, rot_euler=rot)
            _set_uv_rect(bm, f1, u0, u1, v0, v1, axis="auto")
        # 4 corner posts proud by 6mm on X/Y and 2mm on Z
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                pc = rot_m @ Vector((sx * (w * 0.5 - 0.04), sy * (d * 0.5 - 0.04), h * 0.5))
                fc = add_box(bm, pc, (0.08, 0.08, h + 0.004), 0, rot_euler=rot)
                _set_uv_rect(bm, fc, u0, u1, v0, v1, axis="auto", rot90=True)

    # Left tall crate (Z: 0.155..1.40 -> exact 1.40m head-glitch cover!)
    add_mini_crate(-0.56, 0.02, 0.155, 1.12, 1.16, 1.245, rot_z=0.0)
    # Right lower crate (Z: 0.155..0.95)
    add_mini_crate(0.58, -0.02, 0.155, 1.06, 1.12, 0.80, rot_z=0.04)
    # Top small angled crate on right crate (Z: 0.95..1.40)
    add_mini_crate(0.54, 0.04, 0.945, 0.78, 0.76, 0.455, rot_z=-0.08)

    obj = _finalize_prop_mesh("prop_crate_pallet_stack", bm, mat_list, sharp_deg=34.0)
    col = make_ubx_collider("UBX_prop_crate_pallet_stack_00", (0.0, 0.0, 0.70), (2.40, 1.40, 1.40), parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# WP1 PROP 7: prop_davit_lifeboat (5.00 x 1.80 x 2.60m, matches map03 & ref02)
# ---------------------------------------------------------------------------
def build_prop_davit_lifeboat(mats: dict[str, bpy.types.Material]) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_STUCCO_CREAM], mats[MAT_TERRACOTTA], mats[MAT_TRIM], mats[MAT_METAL]]
    M_CREAM, M_TERRA, M_TRIM, M_METAL = 0, 1, 2, 3

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new(UV_TEX_NAME)

    # 1. Twin curved swan-neck davit arms at X = +-1.70, mounted at Y=0.0, Z=0.0, arching outward to +Y=1.25, Z=2.55
    davit_cream = []
    davit_metal = []
    for sx in (-1.0, 1.0):
        xc = sx * 1.70
        # Steel deck base plate (Z: 0.0..0.08)
        davit_metal += add_box(bm, (xc, 0.0, 0.04), (0.36, 0.36, 0.08), M_METAL)
        # Lower angled upright column (Z: 0.06..1.75, leaning slightly outward)
        davit_cream += add_box(bm, (xc, 0.16, 0.92), (0.20, 0.24, 1.76), M_CREAM, rot_euler=(math.radians(-10.0), 0.0, 0.0))
        # Upper overhanging boom arm reaching out over the ocean to (xc, 1.25, 2.52)
        p0 = Vector((xc, 0.26, 1.72))
        p1 = Vector((xc, 1.25, 2.50))
        vec = p1 - p0
        rot = vec.to_track_quat("Y", "Z").to_euler()
        davit_cream += add_box(bm, (p0 + p1) * 0.5, (0.19, vec.length + 0.16, 0.22), M_CREAM, rot_euler=rot)
        # Pulley block housing at boom tip
        davit_metal += add_box(bm, (xc, 1.25, 2.40), (0.16, 0.22, 0.22), M_METAL)
        # Twin angled steel suspension cables from pulley tip down to lifeboat gunwales (Y=1.25 +- 0.58, Z=1.18)
        for sy in (-1.0, 1.0):
            c0 = Vector((xc, 1.25, 2.34))
            c1 = Vector((xc, 1.25 + sy * 0.58, 1.18))
            cvec = c1 - c0
            crot = cvec.to_track_quat("Z", "X").to_euler()
            davit_metal += add_box(bm, (c0 + c1) * 0.5, (0.045, 0.045, cvec.length + 0.10), M_METAL, rot_euler=crot)
    project_box_world_uv(bm, davit_cream + davit_metal)

    # 2. Suspended faceted double-ender terracotta lifeboat (5.00m X, 1.56m Y, Z=0.52..1.32, centered at Y=1.25)
    # 7 cross-section stations along X from stern (-2.50) to bow (+2.50)
    stations_x = (-2.50, -1.95, -1.10, 0.0, 1.10, 1.95, 2.50)
    half_beams = (0.06, 0.48, 0.74, 0.78, 0.74, 0.48, 0.06)
    keel_zs = (0.86, 0.60, 0.53, 0.52, 0.53, 0.60, 0.86)
    chine_zs = (0.98, 0.84, 0.80, 0.79, 0.80, 0.84, 0.98)
    gunwale_zs = (1.34, 1.26, 1.22, 1.21, 1.22, 1.26, 1.34)
    cy = 1.25

    # Build closed faceted hull loft (5 outer profile points per station + interior recessed floor + thick gunwale lip)
    outer_rings = []
    inner_rings = []
    for x, hb, kz, cz, gz in zip(stations_x, half_beams, keel_zs, chine_zs, gunwale_zs):
        # 5-point symmetric U-hull profile: Port gunwale -> Port chine -> Keel -> Starboard chine -> Starboard gunwale
        pts_out = [
            (x, cy - hb, gz),
            (x, cy - hb * 0.76, cz),
            (x, cy, kz),
            (x, cy + hb * 0.76, cz),
            (x, cy + hb, gz),
        ]
        # Inner shell offset inward by 0.09m (closed cockpit trough)
        hb_in = max(hb - 0.09, 0.02)
        pts_in = [
            (x, cy - hb_in, gz),
            (x, cy - hb_in * 0.72, cz + 0.08),
            (x, cy, kz + 0.12),
            (x, cy + hb_in * 0.72, cz + 0.08),
            (x, cy + hb_in, gz),
        ]
        outer_rings.append([bm.verts.new(p) for p in pts_out])
        inner_rings.append([bm.verts.new(p) for p in pts_in])

    u0_c, u1_c, v0_c, v1_c = trim_cell_inner("2B_chevron_band", pad_px=8)
    terra_hull_faces = []
    n_st = len(stations_x)

    for s in range(n_st - 1):
        ro0, ro1 = outer_rings[s], outer_rings[s + 1]
        ri0, ri1 = inner_rings[s], inner_rings[s + 1]
        su0 = u0_c + (s / (n_st - 1)) * (u1_c - u0_c)
        su1 = u0_c + ((s + 1) / (n_st - 1)) * (u1_c - u0_c)

        # Outer hull bands (indices 0->1 and 3->4 are upper sheer bands -> map 2B_chevron_band!)
        for k in range(4):
            f_out = bm.faces.new((ro0[k], ro0[k + 1], ro1[k + 1], ro1[k]))
            if k in (0, 3):
                f_out.material_index = M_TRIM
                uvs = ((su0, v1_c), (su0, v0_c), (su1, v0_c), (su1, v1_c)) if k == 0 else ((su0, v0_c), (su0, v1_c), (su1, v1_c), (su1, v0_c))
                for loop, uv_co in zip(f_out.loops, uvs):
                    loop[uv_layer].uv = uv_co
            else:
                f_out.material_index = M_TERRA
                terra_hull_faces.append(f_out)

            # Inner hull shell (reversed winding so normals point inward into boat)
            f_in = bm.faces.new((ri0[k + 1], ri0[k], ri1[k], ri1[k + 1]))
            f_in.material_index = M_TERRA
            terra_hull_faces.append(f_in)

        # Top gunwale rim caps on port (k=0) and starboard (k=4)
        f_rim_p = bm.faces.new((ro0[0], ro1[0], ri1[0], ri0[0]))
        f_rim_s = bm.faces.new((ri0[4], ri1[4], ro1[4], ro0[4]))
        for f in (f_rim_p, f_rim_s):
            f.material_index = M_TERRA
            terra_hull_faces.append(f)

    # Close stern (s=0) and bow (s=-1) stem end caps between outer & inner rings
    for s_idx, flip in ((0, False), (n_st - 1, True)):
        ro, ri = outer_rings[s_idx], inner_rings[s_idx]
        for k in range(4):
            verts = (ro[k], ri[k], ri[k + 1], ro[k + 1]) if not flip else (ro[k + 1], ri[k + 1], ri[k], ro[k])
            fc = bm.faces.new(verts)
            fc.material_index = M_TERRA
            terra_hull_faces.append(fc)

    # 3 interior timber rowing thwart benches bridging port to starboard inside hull
    for tx in (-1.20, 0.0, 1.20):
        terra_hull_faces += add_box(bm, (tx, cy, 1.00), (0.30, 1.28, 0.06), M_TERRA)

    project_box_world_uv(bm, terra_hull_faces)

    # Ensure strictly planar faces on boat hull (triangulate any twisted loft quads cleanly in bmesh)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])

    obj = _finalize_prop_mesh("prop_davit_lifeboat", bm, mat_list, sharp_deg=22.0)

    # Colliders: simplified convex hull for boat (<= 32 verts) + 2 davit post UBX
    boat_col_verts = []
    for x, hb in ((-2.50, 0.12), (-1.40, 0.78), (1.40, 0.78), (2.50, 0.12)):
        for sy in (-1.0, 1.0):
            boat_col_verts.append((x, cy + sy * hb, 0.54))
            boat_col_verts.append((x, cy + sy * hb, 1.32))
    c0 = make_ucx_convex_collider("UCX_prop_davit_lifeboat_00", boat_col_verts, parent=obj)
    c1 = make_ubx_collider("UBX_prop_davit_lifeboat_01", (-1.70, 0.55, 1.30), (0.36, 1.40, 2.60), parent=obj)
    c2 = make_ubx_collider("UBX_prop_davit_lifeboat_02", (1.70, 0.55, 1.30), (0.36, 1.40, 2.60), parent=obj)
    return [obj], [c0, c1, c2]


# ---------------------------------------------------------------------------
# WP1 PROP 8: prop_bar_stool (0.42 x 0.42 x 0.72m, matches ref04)
# ---------------------------------------------------------------------------
def build_prop_bar_stool(mats: dict[str, bpy.types.Material]) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_TIMBER]]
    bm = bmesh.new()
    faces = []

    # Thick square weathered timber seat (0.40 x 0.40 x 0.065m at Z=0.655..0.72)
    faces += add_box(bm, (0.0, 0.0, 0.6875), (0.40, 0.40, 0.065), 0)
    # 4 subtly splayed legs from Z=0.0..0.67
    splay = math.radians(5.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            faces += add_box(
                bm,
                (sx * 0.145, sy * 0.145, 0.335),
                (0.055, 0.055, 0.675),
                0,
                rot_euler=(sy * splay, -sx * splay, 0.0),
            )
    # 4 horizontal footrest rails (E/W stepped 3mm in Z -> zero coplanar overlap)
    for sy in (-1.0, 1.0):
        faces += add_box(bm, (0.0, sy * 0.155, 0.22), (0.30, 0.04, 0.045), 0)
    for sx in (-1.0, 1.0):
        faces += add_box(bm, (sx * 0.155, 0.0, 0.225), (0.04, 0.30, 0.045), 0)

    project_box_world_uv(bm, faces)
    obj = _finalize_prop_mesh("prop_bar_stool", bm, mat_list, sharp_deg=34.0)
    col = make_ubx_collider("UBX_prop_bar_stool_00", (0.0, 0.0, 0.36), (0.42, 0.42, 0.72), parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# WP1 PROP 9: prop_deck_lounger (0.75 x 2.00 x 0.80m, matches map03 & ref02)
# ---------------------------------------------------------------------------
def build_prop_deck_lounger(mats: dict[str, bpy.types.Material]) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_TIMBER], mats[MAT_TEAK]]
    M_TIMB, M_TEAK = 0, 1
    bm = bmesh.new()
    faces = []

    # 4 timber legs (Z: 0.0..0.34)
    for sx in (-0.31, 0.31):
        for sy in (-0.82, 0.72):
            faces += add_box(bm, (sx, sy, 0.17), (0.075, 0.075, 0.34), M_TIMB)
    # 2 longitudinal side frame rails (Y: -0.96..+0.96, Z: 0.28..0.36)
    for sx in (-0.33, 0.33):
        faces += add_box(bm, (sx, 0.0, 0.32), (0.07, 1.96, 0.08), M_TIMB)
    # Cross rails (stepped 3mm in Z -> zero coplanar)
    for sy in (-0.90, 0.18, 0.88):
        faces += add_box(bm, (0.0, sy, 0.317), (0.62, 0.065, 0.072), M_TIMB)
    # Flat bed teak slats (Y: -0.94..+0.18, Z: 0.355..0.39)
    for i in range(7):
        yc = -0.84 + i * 0.165
        faces += add_box(bm, (0.0, yc, 0.375), (0.66, 0.13, 0.036), M_TEAK)
    # Reclined backrest side rails & teak slats rising from (Y=+0.22, Z=0.36) to (Y=+0.96, Z=0.80)
    back_len = 0.86
    back_ang = math.radians(32.0)
    pivot_y, pivot_z = 0.22, 0.36
    for sx in (-0.30, 0.30):
        mid_y = pivot_y + math.cos(back_ang) * (back_len * 0.5)
        mid_z = pivot_z + math.sin(back_ang) * (back_len * 0.5)
        faces += add_box(bm, (sx, mid_y, mid_z), (0.065, back_len, 0.065), M_TIMB, rot_euler=(back_ang, 0.0, 0.0))
    for i in range(5):
        t = 0.14 + i * 0.18
        sy = pivot_y + math.cos(back_ang) * (back_len * t)
        sz = pivot_z + math.sin(back_ang) * (back_len * t) + 0.025
        faces += add_box(bm, (0.0, sy, sz), (0.64, 0.125, 0.035), M_TEAK, rot_euler=(back_ang, 0.0, 0.0))
    # Backrest support prop struts down to frame rails
    for sx in (-0.30, 0.30):
        faces += add_box(bm, (sx, 0.72, 0.48), (0.045, 0.045, 0.36), M_TIMB, rot_euler=(math.radians(-18.0), 0.0, 0.0))

    project_box_world_uv(bm, faces)
    obj = _finalize_prop_mesh("prop_deck_lounger", bm, mat_list, sharp_deg=34.0)
    col = make_ubx_collider("UBX_prop_deck_lounger_00", (0.0, 0.0, 0.275), (0.75, 2.00, 0.55), parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# WP1 PROP 10: prop_life_ring (0.70 x 0.14 x 0.70m, back-mount center (0,0,0))
# ---------------------------------------------------------------------------
def build_prop_life_ring(mats: dict[str, bpy.types.Material]) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_TRIM]]
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new(UV_TEX_NAME)

    maj_segs = 12
    min_segs = 6
    maj_r = 0.28
    min_r = 0.07
    y_center = 0.07

    rings = []
    for i in range(maj_segs):
        theta = i * (2.0 * math.pi / maj_segs)
        ct, st = math.cos(theta), math.sin(theta)
        ring = []
        for j in range(min_segs):
            phi = j * (2.0 * math.pi / min_segs)
            cp, sp = math.cos(phi), math.sin(phi)
            r = maj_r + cp * min_r
            x = ct * r
            z = st * r
            y = y_center + sp * min_r
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    u0, u1, v0, v1 = trim_cell_inner("3B_lifering", pad_px=6)
    for i in range(maj_segs):
        ni = (i + 1) % maj_segs
        su0 = u0 + (i / maj_segs) * (u1 - u0)
        su1 = u0 + ((i + 1) / maj_segs) * (u1 - u0)
        for j in range(min_segs):
            nj = (j + 1) % min_segs
            sv0 = v0 + (j / min_segs) * (v1 - v0)
            sv1 = v0 + ((j + 1) / min_segs) * (v1 - v0)
            f = bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
            f.material_index = 0
            for loop, uv_co in zip(f.loops, ((su0, sv0), (su1, sv0), (su1, sv1), (su0, sv1))):
                loop[uv_layer].uv = uv_co

    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    obj = _finalize_prop_mesh("prop_life_ring", bm, mat_list, sharp_deg=20.0)
    return [obj], []


# ---------------------------------------------------------------------------
# WP1 PROP 11: prop_deck_cover_chest (2.00 x 1.00 x 1.10m, waist cover)
# ---------------------------------------------------------------------------
def build_prop_deck_cover_chest(mats: dict[str, bpy.types.Material]) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    mat_list = [mats[MAT_METAL], mats[MAT_STUCCO_TEAL]]
    M_METAL, M_TEAL = 0, 1
    bm = bmesh.new()
    faces = []

    # Heavy charcoal steel skid base (Z: 0.0..0.10)
    faces += add_box(bm, (0.0, 0.0, 0.05), (1.96, 0.96, 0.10), M_METAL)
    # Main dusty-teal painted locker body (Z: 0.095..0.94)
    faces += add_box(bm, (0.0, 0.0, 0.5175), (1.88, 0.88, 0.845), M_TEAL)
    # 4 corner + 2 center vertical steel reinforcement ribs (Z: 0.088..0.962 -> embeds into skid & lid, zero coplanar)
    for sx in (-0.94, 0.0, 0.94):
        for sy in (-0.44, 0.44):
            faces += add_box(bm, (sx, sy, 0.525), (0.12, 0.12, 0.874), M_METAL)
    # Overhanging chamfered steel lid (Z: 0.945..1.055) + top teal cap panel (Z: 1.05..1.10 -> exact 1.10m!)
    faces += add_box(bm, (0.0, 0.0, 1.00), (2.00, 1.00, 0.11), M_METAL)
    faces += add_box(bm, (0.0, 0.0, 1.075), (1.84, 0.84, 0.05), M_TEAL)
    # Front latch plates & side grab handles
    for sx in (-0.48, 0.48):
        faces += add_box(bm, (sx, -0.495, 0.94), (0.14, 0.05, 0.16), M_METAL)
        faces += add_box(bm, (sx, 0.495, 0.94), (0.14, 0.05, 0.16), M_METAL)

    project_box_world_uv(bm, faces)
    obj = _finalize_prop_mesh("prop_deck_cover_chest", bm, mat_list, sharp_deg=34.0)
    col = make_ubx_collider("UBX_prop_deck_cover_chest_00", (0.0, 0.0, 0.55), (2.00, 1.00, 1.10), parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# Gate 1 Review & Lit Staging Renders
# ---------------------------------------------------------------------------
def _make_scale_mannequin(location: tuple[float, float, float]) -> bpy.types.Object:
    """Create a neutral 1.80m human scale reference mannequin (eye 1.65m, waist 1.10m)."""
    bm = bmesh.new()
    # Legs (Z: 0.0..0.88), Torso (Z: 0.88..1.48), Head (Z: 1.52..1.80), Arms
    add_box(bm, (-0.11, 0.0, 0.44), (0.14, 0.16, 0.88))
    add_box(bm, (0.11, 0.0, 0.44), (0.14, 0.16, 0.88))
    add_box(bm, (0.0, 0.0, 1.18), (0.42, 0.24, 0.62))
    add_box(bm, (-0.28, 0.0, 1.16), (0.12, 0.14, 0.58))
    add_box(bm, (0.28, 0.0, 1.16), (0.12, 0.14, 0.58))
    add_box(bm, (0.0, 0.0, 1.65), (0.22, 0.24, 0.28))  # Crown at Z = 1.79..1.80m
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new("ScaleMannequin_180cm")
    bm.to_mesh(mesh)
    bm.free()
    mat = bpy.data.materials.new("_ScaleMannequin")
    if not getattr(mat, "node_tree", None):
        mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = hex_to_linear("#6E7B88")
    bsdf.inputs["Roughness"].default_value = 0.72
    mesh.materials.append(mat)
    obj = bpy.data.objects.new("ScaleMannequin_180cm", mesh)
    obj.location = location
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _make_teak_stage(mats: dict[str, bpy.types.Material]) -> bpy.types.Object:
    bm = bmesh.new()
    faces = add_box(bm, (0.0, 0.0, -0.10), (16.0, 10.0, 0.20), 0)
    project_box_world_uv(bm, faces)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new("Gate1_TeakStage")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mats[MAT_TEAK])
    obj = bpy.data.objects.new("Gate1_TeakStage", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def render_gate1_pilot_sheets(pilot_fbxs: dict[str, Path], mats: dict[str, bpy.types.Material]) -> tuple[Path, Path]:
    """Render gate_01_pilot_review.png (bx_review with culling=True) and gate_01_pilot_lit.png."""
    clear_scene()
    mats = append_shared_materials()

    # Rebuild the 5 pilot props in one staging scene for both review & lit renders
    builders = {
        "prop_bar_kiosk": build_prop_bar_kiosk,
        "prop_crate_large": build_prop_crate_large,
        "prop_crate_small": build_prop_crate_small,
        "prop_mezcal_barrel": build_prop_mezcal_barrel,
        "prop_agave_planter": build_prop_agave_planter,
        "prop_crate_pallet_stack": build_prop_crate_pallet_stack,
        "prop_davit_lifeboat": build_prop_davit_lifeboat,
        "prop_bar_stool": build_prop_bar_stool,
        "prop_deck_lounger": build_prop_deck_lounger,
        "prop_life_ring": build_prop_life_ring,
        "prop_deck_cover_chest": build_prop_deck_cover_chest,
    }
    stage_positions = {
        "prop_bar_kiosk": (0.0, 1.0, 0.0),
        "prop_crate_large": (-4.1, -0.7, 0.0),
        "prop_crate_small": (-4.1, -0.7, 1.10),  # stacked on large crate (shows exact scale fit!)
        "prop_mezcal_barrel": (-2.5, -1.5, 0.0),
        "prop_agave_planter": (2.3, -1.5, 0.0),
    }

    render_objs = []
    for asset_id in PILOT_IDS:
        r_objs, c_objs = builders[asset_id](mats)
        for c in c_objs:
            bpy.data.objects.remove(c, do_unlink=True)
        for o in r_objs:
            o.location = stage_positions[asset_id]
            render_objs.append(o)
    bpy.context.view_layer.update()

    # 1. gate_01_pilot_review.png via bx_review.review() with culling=True
    review_out = RENDERS_DIR / "gate_01_pilot_review.png"
    with tempfile.TemporaryDirectory() as tmp:
        sheet_path = R.review(
            render_objs,
            tmp,
            views=("front", "threequarter", "top", "low"),
            modes=("matcap", "wire", "silhouette"),
            res=384,
            culling=True,
        )
        Path(review_out).write_bytes(Path(sheet_path).read_bytes())

    # 2. gate_01_pilot_lit.png on MAT_TeakDeck_Planks beside 1.8m scale mannequin under 4:1 golden sun
    lit_out = RENDERS_DIR / "gate_01_pilot_lit.png"
    _make_teak_stage(mats)
    _make_scale_mannequin((3.8, -1.1, 0.0))

    scene = bpy.context.scene
    configure_cycles_device(scene, prefer_metal=True)
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1536
    scene.render.resolution_y = 1024
    scene.render.image_settings.file_format = "PNG"
    setup_golden_hour_rig(scene, include_haze=False)

    cam = create_camera(scene, "Gate1_LitCam", pos=(-4.4, -8.8, 2.75), target=(-0.1, 0.1, 1.35), fov_deg=60.0)
    scene.camera = cam
    scene.render.filepath = str(lit_out)
    bpy.ops.render.render(write_still=True)

    # Save master staging blend for quick inspection
    MASTERS_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTERS_DIR / "wp1_pilot_props.blend"))
    return review_out, lit_out


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot-only", action="store_true", help="Build only the 5 Gate 1 pilot props and Gate 1 renders.")
    args = parser.parse_args(argv)

    ensure_output_dirs()
    builders = {
        "prop_bar_kiosk": build_prop_bar_kiosk,
        "prop_crate_large": build_prop_crate_large,
        "prop_crate_small": build_prop_crate_small,
        "prop_mezcal_barrel": build_prop_mezcal_barrel,
        "prop_agave_planter": build_prop_agave_planter,
        "prop_crate_pallet_stack": build_prop_crate_pallet_stack,
        "prop_davit_lifeboat": build_prop_davit_lifeboat,
        "prop_bar_stool": build_prop_bar_stool,
        "prop_deck_lounger": build_prop_deck_lounger,
        "prop_life_ring": build_prop_life_ring,
        "prop_deck_cover_chest": build_prop_deck_cover_chest,
    }
    target_ids = PILOT_IDS if args.pilot_only else tuple(builders.keys())

    reports = {}
    fbx_map: dict[str, Path] = {}
    all_ok = True

    for asset_id in target_ids:
        clear_scene()
        mats = append_shared_materials()
        render_objs, collider_objs = builders[asset_id](mats)
        out_fbx = PROPS_OUT_DIR / f"{asset_id}.fbx"
        rep = audit_and_export_unity_fbx(
            asset_id=asset_id,
            render_objs=render_objs,
            collider_objs=collider_objs,
            out_fbx_path=out_fbx,
            ground=None if asset_id == "prop_life_ring" else 0.0,
            run_shading_audit=True,
        )
        fbx_map[asset_id] = out_fbx
        reports[asset_id] = rep
        asset_ok = rep["audit_pass"] and rep["shading_pass"] and rep["round_trip_pass"]
        if not asset_ok:
            all_ok = False
        print(
            f"[WP1] {asset_id}: tris={rep['lod0_tris']} fbx_kb={rep['fbx_bytes']//1024} "
            f"audit={rep['audit_pass']} shading={rep['shading_pass']} rt={rep['round_trip_pass']} "
            f"errs={rep['audit_errors']} sh_v={rep['shading_verdict']} rt_d={rep['round_trip_diffs']}",
            flush=True,
        )

    summary = {
        "gate": "gate_01_pilot" if args.pilot_only else "wp1_full",
        "all_passed": all_ok,
        "assets": {
            k: {
                "lod0_tris": v["lod0_tris"],
                "fbx_bytes": v["fbx_bytes"],
                "audit_pass": v["audit_pass"],
                "shading_pass": v["shading_pass"],
                "round_trip_pass": v["round_trip_pass"],
                "audit_errors": v["audit_errors"],
                "shading_verdict": v["shading_verdict"],
                "round_trip_diffs": v["round_trip_diffs"],
            }
            for k, v in reports.items()
        },
    }
    report_out = REPORTS_DIR / ("gate_01_pilot_report.json" if args.pilot_only else "wp1_props_report.json")
    report_out.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if args.pilot_only:
        print("[WP1] Rendering Gate 1 review & lit verification PNGs...", flush=True)
        render_gate1_pilot_sheets(fbx_map, {})

    print("WP1_RESULT=" + json.dumps({"all_passed": all_ok, "report": str(report_out)}), flush=True)
    if not all_ok:
        sys.exit(2)


if __name__ == "__main__":
    main()
