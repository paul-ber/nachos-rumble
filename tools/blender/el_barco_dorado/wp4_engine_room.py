"""WP4: Below-Deck Engine Room Corridor, Tunnels, Bulkheads, Ladders, Generators, and Pipes (6 assets)."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from config import (  # noqa: E402
    MAT_METAL,
    MAT_STUCCO_CREAM,
    MAT_STUCCO_TEAL,
    MAT_TRIM,
    MESHES_DIR,
    REPORTS_DIR,
    UV_TEX_NAME,
    ensure_output_dirs,
    ensure_skill_paths,
    trim_cell_inner,
)
from lib.export_utils import (  # noqa: E402
    append_shared_materials,
    audit_and_export_unity_fbx,
)
from lib.mesh_utils import (  # noqa: E402
    add_box,
    add_box_bounds,
    clear_scene,
    ensure_uv_layers,
    make_ubx_collider,
)
from lib.uv_utils import (  # noqa: E402
    build_lightmap_uvs,
    project_box_world_uv,
)

ensure_skill_paths()
import bx_hardsurface as HS  # noqa: E402

ENG_OUT_DIR = MESHES_DIR / "EngineRoom"


def _set_uv_rect(bm: bmesh.types.BMesh, faces, u0: float, u1: float, v0: float, v1: float, axis: str = "auto") -> None:
    uv_layer = bm.loops.layers.uv.get(UV_TEX_NAME) or bm.loops.layers.uv.new(UV_TEX_NAME)
    du, dv = u1 - u0, v1 - v0
    for face in faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        pts = []
        for loop in face.loops:
            co = loop.vert.co
            if axis == "xy" or (axis == "auto" and az >= ax and az >= ay):
                pts.append((co.x, co.y))
            elif axis == "xz" or (axis == "auto" and ay >= ax):
                pts.append((co.x, co.z))
            else:
                pts.append((co.y, co.z))
        min_a, max_a = min(p[0] for p in pts), max(p[0] for p in pts)
        min_b, max_b = min(p[1] for p in pts), max(p[1] for p in pts)
        span_a = max(max_a - min_a, 1e-6)
        span_b = max(max_b - min_b, 1e-6)
        for loop, (pa, pb) in zip(face.loops, pts):
            loop[uv_layer].uv = (u0 + ((pa - min_a) / span_a) * du, v0 + ((pb - min_b) / span_b) * dv)


def _finalize_mesh(name: str, bm: bmesh.types.BMesh, materials: list[bpy.types.Material], sharp_deg: float = 30.0) -> bpy.types.Object:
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


# ---------------------------------------------------------------------------
# 1. sub_engine_room_shell (16.0 x 5.2 x 2.70m, matches ref03_engine_room_interior)
# ---------------------------------------------------------------------------
def build_sub_engine_room_shell(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_METAL], mats[MAT_STUCCO_TEAL], mats[MAT_STUCCO_CREAM], mats[MAT_TRIM]]
    M_METAL, M_TEAL, M_CREAM, M_TRIM = 0, 1, 2, 3

    bm = bmesh.new()
    faces = []

    # 1. Industrial marine steel floor slab (X: -8..+8, Y: -2.6..+2.6, Z: -0.16..0.0)
    faces += add_box_bounds(bm, -8.0, 8.0, -2.60, 2.60, -0.16, 0.0, M_METAL)

    # 2. Overhead ceiling slab (X: -8..+8, Y: -2.6..+2.6, Z: 2.58..2.70 -> 2.58m clear headroom!)
    faces += add_box_bounds(bm, -8.0, 8.0, -2.60, 2.60, 2.58, 2.70, M_CREAM)

    # 3. North full-length banded wall (Y: +2.40..+2.60, Z: 0.002..2.578)
    faces += add_box_bounds(bm, -8.0, 8.0, 2.40, 2.60, 0.002, 1.15, M_METAL)
    faces += add_box_bounds(bm, -8.0, 8.0, 2.402, 2.598, 1.152, 1.55, M_TEAL)
    faces += add_box_bounds(bm, -8.0, 8.0, 2.404, 2.596, 1.552, 2.578, M_CREAM)

    # 4. South banded wall with open 2.0m Hatch portal at X: +1.0..+3.0 (Z: 0..2.50!)
    for xa, xb in ((-8.0, 1.0), (3.0, 8.0)):
        faces += add_box_bounds(bm, xa, xb, -2.60, -2.40, 0.002, 1.15, M_METAL)
        faces += add_box_bounds(bm, xa, xb, -2.598, -2.402, 1.152, 1.55, M_TEAL)
        faces += add_box_bounds(bm, xa, xb, -2.596, -2.404, 1.552, 2.578, M_CREAM)
    # Lintel above South hatch portal (Z: 2.48..2.578, X: +1.004..+2.996)
    faces += add_box_bounds(bm, 1.004, 2.996, -2.59, -2.41, 2.48, 2.578, M_METAL)

    # 5. West (X=-8) and East (X=+8) end walls framing open 3.0m x 2.55m tunnel portals (Y: -1.5..+1.5)
    for sx in (-1.0, 1.0):
        xa, xb = (-8.0, -7.80) if sx < 0 else (7.80, 8.0)
        for ya, yb in ((-2.395, -1.50), (1.50, 2.395)):
            faces += add_box_bounds(bm, xa, xb, ya, yb, 0.004, 1.148, M_METAL)
            faces += add_box_bounds(bm, xa + 0.003, xb - 0.003, ya, yb, 1.152, 1.548, M_TEAL)
            faces += add_box_bounds(bm, xa + 0.005, xb - 0.005, ya, yb, 1.552, 2.576, M_CREAM)

    # 6. Heavy structural steel hull ribs every 2.0m along North/South walls + overhead cross beams (matches ref03!)
    for rx in (-7.0, -5.0, -3.0, -1.0, 1.0, 3.0, 5.0, 7.0):
        # Overhead beam (Z: 2.44..2.576 -> 2.44m headroom >= 2.35m!)
        faces += add_box_bounds(bm, rx - 0.11, rx + 0.11, -2.39, 2.39, 2.44, 2.576, M_METAL)
        # North vertical rib
        faces += add_box_bounds(bm, rx - 0.10, rx + 0.10, 2.18, 2.395, 0.003, 2.438, M_METAL)
        # South vertical rib (skip inside hatch portal X=+1..+3 -> place cleanly at edges +0.88 and +3.12!)
        srx = 0.88 if rx == 1.0 else (3.12 if rx == 3.0 else rx)
        faces += add_box_bounds(bm, srx - 0.10, srx + 0.10, -2.395, -2.18, 0.003, 2.438, M_METAL)

    project_box_world_uv(bm, faces)

    # 7. Warm amber bulkhead wall sconces along North & South walls (matches ref03!)
    u0_l, u1_l, v0_l, v1_l = trim_cell_inner("3B_lamp", pad_px=8)
    for lx in (-6.0, -2.0, 2.0, 6.0):
        # North wall sconce
        lh = add_box(bm, (lx, 2.36, 1.88), (0.24, 0.08, 0.44), M_METAL)
        project_box_world_uv(bm, lh)
        ll = add_box(bm, (lx, 2.30, 1.88), (0.16, 0.05, 0.34), M_TRIM)
        _set_uv_rect(bm, ll, u0_l, u1_l, v0_l, v1_l, axis="xz")
        # South wall sconce (skip X=+2 inside hatch portal)
        if lx != 2.0:
            lh2 = add_box(bm, (lx, -2.36, 1.88), (0.24, 0.08, 0.44), M_METAL)
            project_box_world_uv(bm, lh2)
            ll2 = add_box(bm, (lx, -2.30, 1.88), (0.16, 0.05, 0.34), M_TRIM)
            _set_uv_rect(bm, ll2, u0_l, u1_l, v0_l, v1_l, axis="xz")

    obj = _finalize_mesh("sub_engine_room_shell", bm, mat_list, sharp_deg=32.0)

    c0 = make_ubx_collider("UBX_sub_engine_room_shell_00", (0.0, 0.0, -0.08), (16.0, 5.20, 0.16), parent=obj)
    c1 = make_ubx_collider("UBX_sub_engine_room_shell_01", (0.0, 0.0, 2.64), (16.0, 5.20, 0.12), parent=obj)
    c2 = make_ubx_collider("UBX_sub_engine_room_shell_02", (0.0, 2.50, 1.35), (16.0, 0.20, 2.70), parent=obj)
    c3 = make_ubx_collider("UBX_sub_engine_room_shell_03", (-3.5, -2.50, 1.35), (9.0, 0.20, 2.70), parent=obj)
    c4 = make_ubx_collider("UBX_sub_engine_room_shell_04", (5.5, -2.50, 1.35), (5.0, 0.20, 2.70), parent=obj)
    c5 = make_ubx_collider("UBX_sub_engine_room_shell_05", (-7.9, 2.0, 1.35), (0.20, 1.10, 2.70), parent=obj)
    return [obj], [c0, c1, c2, c3, c4, c5]


# ---------------------------------------------------------------------------
# 2. sub_tunnel_segment_4m (4.0 x 3.0 x 2.70m, pivot floor west-center (0,0,0))
# ---------------------------------------------------------------------------
def build_sub_tunnel_segment_4m(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_METAL], mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL], mats[MAT_TRIM]]
    M_METAL, M_CREAM, M_TEAL, M_TRIM = 0, 1, 2, 3

    bm = bmesh.new()
    faces = []

    # Floor (Z: -0.15..0.0) & Ceiling (Z: 2.58..2.70 -> 2.58m headroom!)
    faces += add_box_bounds(bm, 0.0, 4.0, -1.50, 1.50, -0.15, 0.0, M_METAL)
    faces += add_box_bounds(bm, 0.0, 4.0, -1.50, 1.50, 2.58, 2.70, M_CREAM)

    # North & South banded tunnel walls (Z: 0.002..2.578)
    for sy in (-1.0, 1.0):
        ya, yb = (1.32, 1.50) if sy > 0 else (-1.50, -1.32)
        faces += add_box_bounds(bm, 0.0, 4.0, ya, yb, 0.002, 1.15, M_METAL)
        faces += add_box_bounds(bm, 0.0, 4.0, ya + 0.002, yb - 0.002, 1.152, 1.55, M_TEAL)
        faces += add_box_bounds(bm, 0.0, 4.0, ya + 0.004, yb - 0.004, 1.552, 2.578, M_CREAM)

    # Structural steel rib frames at X = 0.25 and 3.75 (2.46m clear height, 2.48m clear width)
    for rx in (0.25, 3.75):
        faces += add_box_bounds(bm, rx - 0.09, rx + 0.09, -1.315, 1.315, 2.46, 2.576, M_METAL)
        faces += add_box_bounds(bm, rx - 0.08, rx + 0.08, 1.18, 1.315, 0.003, 2.458, M_METAL)
        faces += add_box_bounds(bm, rx - 0.08, rx + 0.08, -1.315, -1.18, 0.003, 2.458, M_METAL)

    project_box_world_uv(bm, faces)

    # Warm amber ceiling light strip centered at X=2.0, Z=2.50..2.575
    lh = add_box(bm, (2.0, 0.0, 2.55), (1.30, 0.26, 0.05), M_METAL)
    project_box_world_uv(bm, lh)
    ll = add_box(bm, (2.0, 0.0, 2.515), (1.16, 0.16, 0.03), M_TRIM)
    u0_l, u1_l, v0_l, v1_l = trim_cell_inner("3B_lamp", pad_px=8)
    _set_uv_rect(bm, ll, u0_l, u1_l, v0_l, v1_l, axis="xy")

    obj = _finalize_mesh("sub_tunnel_segment_4m", bm, mat_list, sharp_deg=32.0)

    c0 = make_ubx_collider("UBX_sub_tunnel_segment_4m_00", (2.0, 0.0, -0.075), (4.0, 3.0, 0.15), parent=obj)
    c1 = make_ubx_collider("UBX_sub_tunnel_segment_4m_01", (2.0, 0.0, 2.64), (4.0, 3.0, 0.12), parent=obj)
    c2 = make_ubx_collider("UBX_sub_tunnel_segment_4m_02", (2.0, 1.41, 1.35), (4.0, 0.18, 2.70), parent=obj)
    c3 = make_ubx_collider("UBX_sub_tunnel_segment_4m_03", (2.0, -1.41, 1.35), (4.0, 0.18, 2.70), parent=obj)
    return [obj], [c0, c1, c2, c3]


# ---------------------------------------------------------------------------
# 3. sub_bulkhead_pinch (1.0 x 3.0 x 2.70m, 1.88m x 2.38m clear doorway, matches ref03!)
# ---------------------------------------------------------------------------
def build_sub_bulkhead_pinch(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_METAL], mats[MAT_TRIM]]
    M_METAL, M_TRIM = 0, 1

    bm = bmesh.new()
    faces = []

    # Left & right thick marine bulkhead jamb piers (leaving clear 1.88m doorway Y: -0.94..+0.94 >= 1.80m!)
    faces += add_box_bounds(bm, -0.50, 0.50, -1.50, -0.94, 0.0, 2.70, M_METAL)
    faces += add_box_bounds(bm, -0.50, 0.50, 0.94, 1.50, 0.0, 2.70, M_METAL)
    # Overhead steel lintel header (Z: 2.38..2.70 -> 2.38m clear height >= 2.35m!)
    faces += add_box_bounds(bm, -0.495, 0.495, -0.938, 0.938, 2.38, 2.695, M_METAL)
    project_box_world_uv(bm, faces)

    # Marine caution hazard stripe plates on West & East jamb faces + warm overhead doorway lamp
    u0_c, u1_c, v0_c, v1_c = trim_cell_inner("3C_caution", pad_px=8)
    u0_l, u1_l, v0_l, v1_l = trim_cell_inner("3B_lamp", pad_px=8)
    for sy in (-1.0, 1.0):
        yc = sy * 0.932
        cf = add_box(bm, (0.0, yc, 1.15), (0.86, 0.03, 2.15), M_TRIM)
        _set_uv_rect(bm, cf, u0_c, u1_c, v0_c, v1_c, axis="xz")
    for sx in (-1.0, 1.0):
        lf = add_box(bm, (sx * 0.51, 0.0, 2.54), (0.04, 0.80, 0.14), M_TRIM)
        _set_uv_rect(bm, lf, u0_l, u1_l, v0_l, v1_l, axis="yz")

    obj = _finalize_mesh("sub_bulkhead_pinch", bm, mat_list, sharp_deg=32.0)
    c0 = make_ubx_collider("UBX_sub_bulkhead_pinch_00", (0.0, -1.22, 1.35), (1.0, 0.56, 2.70), parent=obj)
    c1 = make_ubx_collider("UBX_sub_bulkhead_pinch_01", (0.0, 1.22, 1.35), (1.0, 0.56, 2.70), parent=obj)
    return [obj], [c0, c1]


# ---------------------------------------------------------------------------
# 4. sub_ladder_shaft (2.5 x 3.0 x 3.15m, open 1.2x1.2m deck hatch + 10-rung ladder)
# ---------------------------------------------------------------------------
def build_sub_ladder_shaft(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_METAL], mats[MAT_STUCCO_TEAL], mats[MAT_TRIM]]
    M_METAL, M_TEAL, M_TRIM = 0, 1, 2

    bm = bmesh.new()
    faces = []

    # Floor slab (X: -1.25..+1.25, Y: -1.50..+1.50, Z: -0.15..0.0)
    faces += add_box_bounds(bm, -1.25, 1.25, -1.50, 1.50, -0.15, 0.0, M_METAL)
    # West, North, South shaft walls (East X=+1.25 open into tunnel!)
    faces += add_box_bounds(bm, -1.25, -1.07, -1.50, 1.50, 0.002, 2.70, M_METAL)
    faces += add_box_bounds(bm, -1.068, 1.25, 1.32, 1.50, 0.002, 2.70, M_TEAL)
    faces += add_box_bounds(bm, -1.068, 1.25, -1.50, -1.32, 0.002, 2.70, M_TEAL)

    # Ceiling slabs around exact 1.20x1.20m vertical hatch shaft (X: -0.60..+0.60, Y: -0.60..+0.60, Z: 2.58..2.70)
    faces += add_box_bounds(bm, -1.065, -0.60, -1.318, 1.318, 2.58, 2.70, M_METAL)
    faces += add_box_bounds(bm, 0.60, 1.25, -1.318, 1.318, 2.58, 2.70, M_METAL)
    faces += add_box_bounds(bm, -0.598, 0.598, 0.60, 1.318, 2.582, 2.698, M_METAL)
    faces += add_box_bounds(bm, -0.598, 0.598, -1.318, -0.60, 2.582, 2.698, M_METAL)

    # Raised hatch coaming collar rising through Main Deck cutout (Z: 2.702..3.15, framing 1.2x1.2m clear opening!)
    collar_faces = []
    collar_faces += add_box_bounds(bm, -0.72, 0.72, 0.60, 0.72, 2.702, 3.15, M_TRIM)
    collar_faces += add_box_bounds(bm, -0.72, 0.72, -0.72, -0.60, 2.702, 3.15, M_TRIM)
    collar_faces += add_box_bounds(bm, -0.72, -0.60, -0.598, 0.598, 2.704, 3.148, M_TRIM)
    collar_faces += add_box_bounds(bm, 0.60, 0.72, -0.598, 0.598, 2.704, 3.148, M_TRIM)
    u0_c, u1_c, v0_c, v1_c = trim_cell_inner("3C_caution", pad_px=8)
    _set_uv_rect(bm, collar_faces, u0_c, u1_c, v0_c, v1_c, axis="auto")

    # Vertical marine steel ladder (width 0.60m, 10 rungs at 0.30m spacing, 0.18m standoff from hatch west wall X=-0.60)
    # Ladder rails at X = -0.42, Y = +-0.30, Z = 0.0..3.12 + wall standoff brackets to West shaft wall (X=-1.08)
    for sy in (-1.0, 1.0):
        faces += add_box(bm, (-0.42, sy * 0.30, 1.56), (0.055, 0.055, 3.12), M_METAL)
        for zb in (0.45, 1.50, 2.55):
            faces += add_box_bounds(bm, -1.08, -0.41, sy * 0.30 - 0.025, sy * 0.30 + 0.025, zb - 0.025, zb + 0.025, M_METAL)
    for i in range(10):
        zr = 0.25 + i * 0.30
        faces += add_box(bm, (-0.42, 0.0, zr), (0.04, 0.58, 0.04), M_METAL)

    project_box_world_uv(bm, faces)
    obj = _finalize_mesh("sub_ladder_shaft", bm, mat_list, sharp_deg=32.0)

    c0 = make_ubx_collider("UBX_sub_ladder_shaft_00", (-1.16, 0.0, 1.35), (0.18, 3.0, 2.70), parent=obj)
    c1 = make_ubx_collider("UBX_sub_ladder_shaft_01", (0.0, 1.41, 1.35), (2.5, 0.18, 2.70), parent=obj)
    c2 = make_ubx_collider("UBX_sub_ladder_shaft_02", (0.0, -1.41, 1.35), (2.5, 0.18, 2.70), parent=obj)
    c3 = make_ubx_collider("UBX_sub_ladder_shaft_03", (0.0, 0.0, -0.075), (2.5, 3.0, 0.15), parent=obj)
    c_trig = make_ubx_collider("UBX_LADDER_TRIGGER", (-0.42, 0.0, 1.55), (0.35, 0.65, 3.10), parent=obj)
    return [obj], [c0, c1, c2, c3, c_trig]


# ---------------------------------------------------------------------------
# 5. sub_engine_generator (4.0 x 1.4 x 1.50m cover body + copper exhaust manifold, matches ref03!)
# ---------------------------------------------------------------------------
def build_sub_engine_generator(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_METAL], mats[MAT_STUCCO_TEAL], mats[MAT_TRIM]]
    M_METAL, M_TEAL, M_TRIM = 0, 1, 2

    bm = bmesh.new()
    faces = []

    # 1. Stepped heavy steel/concrete base plinth (4.00 x 1.40 x 0.16m)
    faces += add_box_bounds(bm, -2.00, 2.00, -0.70, 0.70, 0.0, 0.16, M_METAL)

    # 2. Lower decorative skirt housing (3.88 x 1.30 x 0.60m, Z: 0.162..0.76) wrapped in 2A_triangle_band (matches ref03!)
    skirt = add_box_bounds(bm, -1.94, 1.94, -0.65, 0.65, 0.162, 0.76, M_TRIM)
    u0_2a, u1_2a, v0_2a, v1_2a = trim_cell_inner("2A_triangle_band", pad_px=8)
    for f in skirt:
        if abs(f.normal.y) > 0.9:
            _set_uv_rect(bm, [f], u0_2a, u1_2a, v0_2a, v1_2a, axis="xz")
        elif abs(f.normal.x) > 0.9:
            _set_uv_rect(bm, [f], u0_2a, u0_2a + (u1_2a - u0_2a) * 0.375, v0_2a, v1_2a, axis="yz")
        else:
            f.material_index = M_METAL
            faces.append(f)

    # 3. Chamfered sloped dusty-teal upper diesel engine cowling (Z: 0.762..1.50m, tapering cleanly at top like ref03!)
    # Convex octagonal frustum extruded along X: -1.90..+1.90
    prof_yz = [
        (-0.64, 0.762),
        (0.64, 0.762),
        (0.64, 1.12),
        (0.38, 1.50),
        (-0.38, 1.50),
        (-0.64, 1.12),
    ]
    rw = [bm.verts.new((-1.90, y, z)) for (y, z) in prof_yz]
    re = [bm.verts.new((1.90, y, z)) for (y, z) in prof_yz]
    n = len(prof_yz)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((rw[i], rw[j], re[j], re[i]))
        f.material_index = M_TEAL
        faces.append(f)
    fw = bm.faces.new(list(reversed(rw)))
    fe = bm.faces.new(re)
    fw.material_index = M_TEAL
    fe.material_index = M_TEAL
    faces.extend([fw, fe])
    bmesh.ops.triangulate(bm, faces=[fw, fe])

    # Recessed industrial dark steel cooling louver ribs along both upper angled flanks (4 per side)
    for sx in (-1.20, -0.45, 0.30, 1.05):
        for sy in (-1.0, 1.0):
            faces += add_box(
                bm,
                (sx, sy * 0.51, 1.30),
                (0.46, 0.08, 0.24),
                M_METAL,
                rot_euler=(sy * math.radians(-34.0), 0.0, 0.0),
            )

    project_box_world_uv(bm, faces)

    # 4. Tarnished copper exhaust collector hood + elbow rising to connect with overhead pipes (Z: 1.50..2.52, matches ref03!)
    u0_cu, u1_cu, v0_cu, v1_cu = trim_cell_inner("3C_copper", pad_px=8)
    cu_faces = []
    # Lower flared copper collector hood centered at X=-0.55, Z=1.502..1.84
    cu_faces += add_box(bm, (-0.55, 0.0, 1.67), (0.92, 0.66, 0.34), M_TRIM)
    # Flanged vertical copper exhaust riser (Z: 1.842..2.46)
    cu_faces += add_box(bm, (-0.55, 0.0, 2.15), (0.44, 0.44, 0.62), M_TRIM)
    # Horizontal copper elbow turning toward North overhead pipe run (Y: 0.0..+0.90 at Z=2.40)
    cu_faces += add_box_bounds(bm, -0.76, -0.34, -0.20, 0.92, 2.26, 2.54, M_TRIM)
    _set_uv_rect(bm, cu_faces, u0_cu, u1_cu, v0_cu, v1_cu, axis="auto")

    obj = _finalize_mesh("sub_engine_generator", bm, mat_list, sharp_deg=28.0)
    col = make_ubx_collider("UBX_sub_engine_generator_00", (0.0, 0.0, 0.75), (4.00, 1.40, 1.50), parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# 6. sub_overhead_pipe_4m (4.0 x 0.8 x 0.35m, ALL Z_local >= 0.0 -> 2.35m headroom!)
# ---------------------------------------------------------------------------
def build_sub_overhead_pipe_4m(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_TRIM], mats[MAT_METAL]]
    M_TRIM, M_METAL = 0, 1

    bm = bmesh.new()
    u0_cu, u1_cu, v0_cu, v1_cu = trim_cell_inner("3C_copper", pad_px=8)
    cu_faces = []
    metal_faces = []

    # Twin parallel 8-sided tarnished copper exhaust pipes spanning X: 0..4.0, Y = -0.22 & +0.22, Z: 0.02..0.30
    segs = 8
    rad = 0.135
    zc = 0.165  # lowest point Z = 0.165 - 0.135 = +0.030m >= 0.0 -> guaranteed >= 2.38m headroom!
    for py in (-0.22, 0.22):
        r0 = []
        r1 = []
        for i in range(segs):
            ang = (i + 0.5) * (2.0 * math.pi / segs)
            dy, dz = math.cos(ang) * rad, math.sin(ang) * rad
            r0.append(bm.verts.new((0.0, py + dy, zc + dz)))
            r1.append(bm.verts.new((4.0, py + dy, zc + dz)))
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            f.material_index = M_TRIM
            cu_faces.append(f)
        fb = bm.faces.new(list(reversed(r0)))
        fe = bm.faces.new(r1)
        fb.material_index = M_TRIM
        fe.material_index = M_TRIM
        cu_faces.extend([fb, fe])

    _set_uv_rect(bm, cu_faces, u0_cu, u1_cu, v0_cu, v1_cu, axis="auto")

    # 2 steel pipe collar clamps & overhead ceiling hanger brackets (X = 0.80 & 3.20, Z: 0.01..0.35)
    for cx in (0.80, 3.20):
        metal_faces += add_box_bounds(bm, cx - 0.07, cx + 0.07, -0.39, 0.39, 0.01, 0.34, M_METAL)
        metal_faces += add_box_bounds(bm, cx - 0.06, cx + 0.06, -0.36, 0.36, 0.342, 0.35, M_METAL)
    project_box_world_uv(bm, metal_faces)

    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    obj = _finalize_mesh("sub_overhead_pipe_4m", bm, mat_list, sharp_deg=24.0)
    return [obj], []


def main() -> None:
    ensure_output_dirs()
    builders = [
        ("sub_engine_room_shell", build_sub_engine_room_shell, None),
        ("sub_tunnel_segment_4m", build_sub_tunnel_segment_4m, None),
        ("sub_bulkhead_pinch", build_sub_bulkhead_pinch, 0.0),
        ("sub_ladder_shaft", build_sub_ladder_shaft, None),
        ("sub_engine_generator", build_sub_engine_generator, 0.0),
        ("sub_overhead_pipe_4m", build_sub_overhead_pipe_4m, None),
    ]
    reports = {}
    all_ok = True
    for asset_id, builder, ground in builders:
        clear_scene()
        mats = append_shared_materials()
        render_objs, collider_objs = builder(mats)
        out_fbx = ENG_OUT_DIR / f"{asset_id}.fbx"
        rep = audit_and_export_unity_fbx(asset_id, render_objs, collider_objs, out_fbx, ground=ground, run_shading_audit=True)
        reports[asset_id] = rep
        ok = rep["audit_pass"] and rep["shading_pass"] and rep["round_trip_pass"]
        if not ok:
            all_ok = False
        print(
            f"[WP4] {asset_id}: tris={rep['lod0_tris']} fbx_kb={rep['fbx_bytes']//1024} "
            f"audit={rep['audit_pass']} shading={rep['shading_pass']} rt={rep['round_trip_pass']} "
            f"errs={rep['audit_errors']} sh_v={rep['shading_verdict']} rt_d={rep['round_trip_diffs']}",
            flush=True,
        )

    out_rep = REPORTS_DIR / "wp4_engine_room_report.json"
    out_rep.write_text(json.dumps({"gate": "wp4_engine_room", "all_passed": all_ok, "assets": {k: {"lod0_tris": v["lod0_tris"], "fbx_bytes": v["fbx_bytes"], "audit_pass": v["audit_pass"], "shading_pass": v["shading_pass"], "round_trip_pass": v["round_trip_pass"]} for k, v in reports.items()}}, indent=2), encoding="utf-8")
    print("WP4_RESULT=" + json.dumps({"all_passed": all_ok, "report": str(out_rep)}), flush=True)
    if not all_ok:
        sys.exit(2)


if __name__ == "__main__":
    main()
