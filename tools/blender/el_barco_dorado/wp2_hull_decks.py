"""WP2: Yacht Hull, Main Deck, Level 2 Walkways, Railings, Stairs, Hatch, and Water (11 assets)."""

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
    MAT_TEAK,
    MAT_TERRACOTTA,
    MAT_TIMBER,
    MAT_TRIM,
    MESHES_DIR,
    PALETTE,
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
)
from lib.mesh_utils import (  # noqa: E402
    add_box,
    add_box_bounds,
    clear_scene,
    ensure_uv_layers,
    make_ramp_collider,
    make_ubx_collider,
    make_ucx_convex_collider,
)
from lib.uv_utils import (  # noqa: E402
    build_lightmap_uvs,
    project_box_world_uv,
)

ensure_skill_paths()
import bx_hardsurface as HS  # noqa: E402

ARCH_OUT_DIR = MESHES_DIR / "Architecture"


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


def _finalize_arch_mesh(
    name: str,
    bm: bmesh.types.BMesh,
    materials: list[bpy.types.Material],
    sharp_deg: float = 32.0,
    use_modifiers: bool = True,
) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ensure_uv_layers(mesh)
    for mat in materials:
        mesh.materials.append(mat)
    mesh.shade_smooth()
    if sharp_deg > 0:
        mesh.set_sharp_from_angle(angle=math.radians(sharp_deg))

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    build_lightmap_uvs(obj, margin=0.02)

    if use_modifiers:
        wn = obj.modifiers.new("BX_WeightedNormal", "WEIGHTED_NORMAL")
        wn.keep_sharp = True
        wn.weight = 50
        tri = obj.modifiers.new("BX_Triangulate", "TRIANGULATE")
        tri.quad_method = "BEAUTY"
        tri.keep_custom_normals = True
        HS.order_stack(obj, pin=True)
    return obj


def _add_deck_with_rect_cutout(
    bm: bmesh.types.BMesh,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    hx0: float,
    hx1: float,
    hy0: float,
    hy1: float,
    z_bot: float,
    z_top: float,
    mat_top: int,
    mat_side: int,
) -> list[bmesh.types.BMFace]:
    """Create a single continuous watertight rectangular deck slab with one open rectangular cutout."""
    xs = [x0, hx0, hx1, x1]
    ys = [y0, hy0, hy1, y1]
    # 4x4 vertex grids at z_bot and z_top
    v_bot = [[bm.verts.new((x, y, z_bot)) for x in xs] for y in ys]
    v_top = [[bm.verts.new((x, y, z_top)) for x in xs] for y in ys]
    faces = []

    def is_hole(ix: int, iy: int) -> bool:
        return ix == 1 and iy == 1

    # Top and bottom faces (8 cells surrounding center hole)
    for iy in range(3):
        for ix in range(3):
            if is_hole(ix, iy):
                continue
            ft = bm.faces.new((v_top[iy][ix], v_top[iy][ix + 1], v_top[iy + 1][ix + 1], v_top[iy + 1][ix]))
            ft.material_index = mat_top
            faces.append(ft)
            fb = bm.faces.new((v_bot[iy][ix + 1], v_bot[iy][ix], v_bot[iy + 1][ix], v_bot[iy + 1][ix + 1]))
            fb.material_index = mat_side
            faces.append(fb)

    # Outer perimeter walls
    for ix in range(3):
        # South (iy=0)
        f = bm.faces.new((v_bot[0][ix], v_bot[0][ix + 1], v_top[0][ix + 1], v_top[0][ix]))
        f.material_index = mat_side
        faces.append(f)
        # North (iy=3)
        f = bm.faces.new((v_bot[3][ix + 1], v_bot[3][ix], v_top[3][ix], v_top[3][ix + 1]))
        f.material_index = mat_side
        faces.append(f)
    for iy in range(3):
        # West (ix=0)
        f = bm.faces.new((v_bot[iy + 1][0], v_bot[iy][0], v_top[iy][0], v_top[iy + 1][0]))
        f.material_index = mat_side
        faces.append(f)
        # East (ix=3)
        f = bm.faces.new((v_bot[iy][3], v_bot[iy + 1][3], v_top[iy + 1][3], v_top[iy][3]))
        f.material_index = mat_side
        faces.append(f)

    # Inner cutout walls (normals facing into the hole)
    hole_edges = [
        (v_bot[1][2], v_bot[1][1], v_top[1][1], v_top[1][2]),  # South inner wall (facing +Y)
        (v_bot[2][1], v_bot[2][2], v_top[2][2], v_top[2][1]),  # North inner wall (facing -Y)
        (v_bot[1][1], v_bot[2][1], v_top[2][1], v_top[1][1]),  # West inner wall (facing +X)
        (v_bot[2][2], v_bot[1][2], v_top[1][2], v_top[2][2]),  # East inner wall (facing -X)
    ]
    for quad in hole_edges:
        f = bm.faces.new(quad)
        f.material_index = mat_side
        faces.append(f)

    return faces


# ---------------------------------------------------------------------------
# 1. arch_hull_midship (28.0 x 20.0 x 5.0m, Z: -5.0..0.0, hatch cutout at (0, -3.75))
# ---------------------------------------------------------------------------
def build_arch_hull_midship(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_TEAK], mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL], mats[MAT_TERRACOTTA]]
    M_TEAK, M_CREAM, M_TEAL, M_TERRA = 0, 1, 2, 3

    bm = bmesh.new()
    # Continuous watertight Main Deck slab (Z: -0.30..0.00) with exact 6.0x2.5m hatch cutout at (0, -3.75)
    deck_faces = _add_deck_with_rect_cutout(
        bm,
        x0=-14.0, x1=14.0, y0=-10.0, y1=10.0,
        hx0=-3.0, hx1=3.0, hy0=-5.0, hy1=-2.5,
        z_bot=-0.30, z_top=0.0,
        mat_top=M_TEAK, mat_side=M_CREAM,
    )

    # Port & Starboard outer hull side shells (Z: -5.0..-0.30, hollow inside Y: -8.6..+8.6 for Engine Room)
    # Extrude banded outer hull profile cleanly along X: -14.0..+14.0
    # Profile (y_out, y_in, z) from waterline keel up to deck soffit
    hull_faces = []
    for side in (-1.0, 1.0):
        # Outer hull bands: cream upper (-0.95..-0.30), teal rubrail (-1.35..-0.95), terracotta boot (-2.25..-1.35), lower hull (-5.0..-2.25)
        bands_spec = [
            (-5.00, -2.25, 8.80, 9.65, M_CREAM),
            (-2.25, -1.35, 9.65, 9.85, M_TERRA),
            (-1.35, -0.95, 9.85, 9.95, M_TEAL),
            (-0.95, -0.30, 9.95, 10.00, M_CREAM),
        ]
        # Build single watertight side wall per side via closed cross-section extrusion along X = -14..+14
        prof_pts = [
            (8.60, -5.00),
            (8.80, -5.00),
            (9.65, -2.25),
            (9.85, -1.35),
            (9.95, -0.95),
            (10.00, -0.30),
            (8.60, -0.30),
        ]
        if side < 0:
            prof_pts = [(-y, z) for (y, z) in reversed(prof_pts)]
        ring_w = [bm.verts.new((-14.0, y, z)) for (y, z) in prof_pts]
        ring_e = [bm.verts.new((14.0, y, z)) for (y, z) in prof_pts]
        n = len(prof_pts)
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((ring_w[i], ring_w[j], ring_e[j], ring_e[i]))
            z_mid = 0.5 * (prof_pts[i][1] + prof_pts[j][1])
            y_mid = abs(0.5 * (prof_pts[i][0] + prof_pts[j][0]))
            if y_mid > 9.1:
                if -1.35 <= z_mid < -0.95:
                    f.material_index = M_TEAL
                elif -2.25 <= z_mid < -1.35:
                    f.material_index = M_TERRA
                else:
                    f.material_index = M_CREAM
            else:
                f.material_index = M_CREAM
            hull_faces.append(f)
        # End caps at X = -14 and X = +14
        fw = bm.faces.new(list(reversed(ring_w)))
        fe = bm.faces.new(ring_e)
        fw.material_index = M_CREAM
        fe.material_index = M_CREAM
        hull_faces.extend([fw, fe])

    # Bottom keel plate connecting Port & Starboard below Engine Room (Z: -5.0..-4.4, X: -14..+14, Y: -8.62..+8.62)
    keel = add_box_bounds(bm, -14.0, 14.0, -8.62, 8.62, -5.0, -4.40, M_CREAM)

    project_box_world_uv(bm, deck_faces + hull_faces + keel)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    obj = _finalize_arch_mesh("arch_hull_midship", bm, mat_list, sharp_deg=28.0)

    # Colliders: 4 deck slabs framing hatch + 2 outer hull sides
    c0 = make_ubx_collider("UBX_arch_hull_midship_00", (-8.5, 0.0, -0.15), (11.0, 20.0, 0.30), parent=obj)
    c1 = make_ubx_collider("UBX_arch_hull_midship_01", (8.5, 0.0, -0.15), (11.0, 20.0, 0.30), parent=obj)
    c2 = make_ubx_collider("UBX_arch_hull_midship_02", (0.0, 3.75, -0.15), (6.0, 12.5, 0.30), parent=obj)
    c3 = make_ubx_collider("UBX_arch_hull_midship_03", (0.0, -7.5, -0.15), (6.0, 5.0, 0.30), parent=obj)
    c4 = make_ubx_collider("UBX_arch_hull_midship_04", (0.0, 9.3, -2.65), (28.0, 1.4, 4.70), parent=obj)
    c5 = make_ubx_collider("UBX_arch_hull_midship_05", (0.0, -9.3, -2.65), (28.0, 1.4, 4.70), parent=obj)
    return [obj], [c0, c1, c2, c3, c4, c5]


# ---------------------------------------------------------------------------
# Shared Tapered Hull End Builder (Stern & Bow with 1.2x1.2m Ladder Shaft Cutout)
# ---------------------------------------------------------------------------
def _build_tapered_hull_end(
    name: str,
    is_bow: bool,
    stations: list[tuple[float, float]],
    ladder_x_center: float,
    mats: dict[str, bpy.types.Material],
):
    mat_list = [mats[MAT_TEAK], mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL], mats[MAT_TERRACOTTA]]
    M_TEAK, M_CREAM, M_TEAL, M_TERRA = 0, 1, 2, 3
    bm = bmesh.new()
    all_faces = []

    # 1. Central rectangular deck slab spanning up to X = +-8.5 with exact 1.2x1.2m ladder shaft cutout
    if is_bow:
        rect_faces = _add_deck_with_rect_cutout(
            bm,
            x0=0.0, x1=8.6, y0=-6.6, y1=6.6,
            hx0=ladder_x_center - 0.60, hx1=ladder_x_center + 0.60,
            hy0=-0.60, hy1=0.60,
            z_bot=-0.30, z_top=0.0,
            mat_top=M_TEAK, mat_side=M_CREAM,
        )
    else:
        rect_faces = _add_deck_with_rect_cutout(
            bm,
            x0=-8.6, x1=0.0, y0=-6.6, y1=6.6,
            hx0=ladder_x_center - 0.60, hx1=ladder_x_center + 0.60,
            hy0=-0.60, hy1=0.60,
            z_bot=-0.30, z_top=0.0,
            mat_top=M_TEAK, mat_side=M_CREAM,
        )
    all_faces.extend(rect_faces)

    # 2. Outer curved deck wings + tapered hull side walls + waist-high curved bulwark (Z: -5.0..+1.10)
    # Build closed station loft along stations = [(x_local, half_beam), ...] ordered from inner joint (x=0) to tip (+-12)
    # Outer deck perimeter fills between central slab edge (y=+-6.6) and curved beam (y=+-hb), plus bow/stern tip deck!
    # To keep zero coplanar overlap with central slab, build the curved hull perimeter shell from Z=-5.0..+1.10
    # and the outer deck rim from Z=-0.30..0.00 cleanly!
    # Even simpler & 100% seamless: loft the solid perimeter ring (outer hull + bulwark + wing deck fill)
    # along the U-shaped perimeter polyline around the stern/bow!
    # Build ordered perimeter points (x, y) from Port joint (0, -10) -> tip -> Starboard joint (0, +10)
    perim_outer = []
    for x, hb in stations:
        perim_outer.append((x, -hb))
    for x, hb in reversed(stations):
        if hb > 0.05:
            perim_outer.append((x, hb))

    # Build thick hull wall + bulwark extrusion along perim_outer (thickness = 0.45m at bulwark, wider below)
    # At each station (x, y), compute inward normal toward (0, 0) / centerline
    wall_t = 0.42
    # Vertical cross-section slices around perimeter (z_bot=-5.0 -> waterline -> deck 0.0 -> bulwark top +1.10)
    # Plus inner deck apron filling cleanly to central rectangular slab!
    rings_out = []
    rings_in = []
    z_levels = [
        (-5.00, 0.85),   # 0 keel
        (-2.25, 0.96),   # 1 waterline lower
        (-1.35, 0.985),  # 2 waterline upper
        (-0.95, 0.995),  # 3 teal stripe upper
        (0.00, 1.00),    # 4 deck sheer
        (0.96, 1.00),    # 5 bulwark cream top
        (1.10, 1.00),    # 6 bulwark teal rail top
    ]

    for px, py in perim_outer:
        r_out = []
        r_in = []
        # Direction inward toward interior point (x_in, 0)
        x_ref = 3.0 if is_bow else -3.0
        in_dir = Vector((x_ref - px, -py)).normalized()
        for z, scale_xy in z_levels:
            # Slight tumblehome flare below waterline
            ox = px if abs(px) < 0.01 else (px * (0.94 + 0.06 * scale_xy))
            oy = py * scale_xy
            r_out.append(bm.verts.new((ox, oy, z)))
            ix = ox + in_dir.x * wall_t
            iy = oy + in_dir.y * wall_t
            # Keep joint x=0 strictly flush at x=0.0
            if abs(px) < 0.01:
                ix = 0.0
                iy = oy - (wall_t if py > 0 else -wall_t)
            r_in.append(bm.verts.new((ix, iy, z)))
        rings_out.append(r_out)
        rings_in.append(r_in)

    n_p = len(perim_outer)
    n_z = len(z_levels)
    for i in range(n_p - 1):
        for k in range(n_z - 1):
            # Outer hull band
            fo = bm.faces.new((rings_out[i][k], rings_out[i + 1][k], rings_out[i + 1][k + 1], rings_out[i][k + 1]))
            if k == 1:
                fo.material_index = M_TERRA
            elif k in (2, 5):
                fo.material_index = M_TEAL
            else:
                fo.material_index = M_CREAM
            all_faces.append(fo)
            # Inner hull / bulwark band
            fi = bm.faces.new((rings_in[i + 1][k], rings_in[i][k], rings_in[i][k + 1], rings_in[i + 1][k + 1]))
            fi.material_index = M_TEAL if k == 5 else M_CREAM
            all_faces.append(fi)
        # Top bulwark cap (k = n_z - 1) and bottom keel rim (k = 0)
        ft = bm.faces.new((rings_out[i][-1], rings_out[i + 1][-1], rings_in[i + 1][-1], rings_in[i][-1]))
        ft.material_index = M_TEAL
        fb = bm.faces.new((rings_in[i][0], rings_in[i + 1][0], rings_out[i + 1][0], rings_out[i][0]))
        fb.material_index = M_CREAM
        all_faces.extend([ft, fb])

    # Cap the two open ends at X = 0 (Port & Starboard joint cross-sections)
    for end_idx, rev in ((0, True), (n_p - 1, False)):
        for k in range(n_z - 1):
            quad = (
                (rings_in[end_idx][k], rings_out[end_idx][k], rings_out[end_idx][k + 1], rings_in[end_idx][k + 1])
                if rev
                else (rings_out[end_idx][k], rings_in[end_idx][k], rings_in[end_idx][k + 1], rings_out[end_idx][k + 1])
            )
            fc = bm.faces.new(quad)
            fc.material_index = M_CREAM
            all_faces.append(fc)

    # 3. Wing & tip teak deck infill slabs (Z: -0.295..-0.002? No: step Z by 3mm ONLY where touching central slab,
    # or better: build exact non-overlapping polygon wings around the central 8.6x13.2m slab!)
    # Outer curved wing slabs (North & South Y=6.6..hb for X=0..8.6) + Tip deck slab (X=8.6..12.0)
    wing_z0, wing_z1 = -0.295, -0.002
    sgn_x = 1.0 if is_bow else -1.0
    for sy in (-1.0, 1.0):
        # Keep wing polygon strictly inside X=0.004..8.596 and outside Y=6.604 -> zero coplanar overlap at X=0 or Y=6.6
        pts_2d = [(sgn_x * 0.005, sy * 6.605)]
        for x, hb in stations:
            if abs(x) <= 8.65:
                px = sgn_x * 0.005 if abs(x) < 0.01 else (sgn_x * 8.595 if abs(x) > 8.5 else x)
                pts_2d.append((px, sy * max(hb - 0.43, 6.62)))
        pts_2d.append((sgn_x * 8.595, sy * 6.605))
        if len(pts_2d) >= 3:
            vb = [bm.verts.new((px, py, wing_z0)) for px, py in pts_2d]
            vt = [bm.verts.new((px, py, wing_z1)) for px, py in pts_2d]
            if (sy > 0) == is_bow:
                vb.reverse()
                vt.reverse()
            f_top = bm.faces.new(vt)
            f_top.material_index = M_TEAK
            f_bot = bm.faces.new(list(reversed(vb)))
            f_bot.material_index = M_CREAM
            all_faces.extend([f_top, f_bot])
            for idx in range(len(vb)):
                nxt = (idx + 1) % len(vb)
                fs = bm.faces.new((vb[idx], vb[nxt], vt[nxt], vt[idx]))
                fs.material_index = M_CREAM
                all_faces.append(fs)

    # Tip deck slab strictly beyond X = +-8.605 and inside hull inner wall (hb - 0.44)
    tip_pts = []
    for x, hb in stations:
        if abs(x) >= 8.4:
            px = sgn_x * 8.605 if abs(x) < 8.7 else x - sgn_x * 0.44
            tip_pts.append((px, -max(hb - 0.44, 0.04)))
    for x, hb in reversed(stations):
        if abs(x) >= 8.4 and hb > 0.05:
            px = sgn_x * 8.605 if abs(x) < 8.7 else x - sgn_x * 0.44
            tip_pts.append((px, max(hb - 0.44, 0.04)))
    if len(tip_pts) >= 3:
        vb = [bm.verts.new((px, py, -0.290)) for px, py in tip_pts]
        vt = [bm.verts.new((px, py, -0.005)) for px, py in tip_pts]
        if not is_bow:
            vb.reverse()
            vt.reverse()
        f_top = bm.faces.new(vt)
        f_top.material_index = M_TEAK
        f_bot = bm.faces.new(list(reversed(vb)))
        f_bot.material_index = M_CREAM
        all_faces.extend([f_top, f_bot])
        for idx in range(len(vb)):
            nxt = (idx + 1) % len(vb)
            fs = bm.faces.new((vb[idx], vb[nxt], vt[nxt], vt[idx]))
            fs.material_index = M_CREAM
            all_faces.append(fs)

    # Bottom keel floor sealing the underside below Z = -4.40
    keel_pts = [(sgn_x * 0.01 if abs(x) < 0.01 else x * 0.94, -max(hb * 0.845, 0.05)) for x, hb in stations]
    for x, hb in reversed(stations):
        if hb > 0.05:
            keel_pts.append((sgn_x * 0.01 if abs(x) < 0.01 else x * 0.94, max(hb * 0.845, 0.05)))
    kb = [bm.verts.new((px, py, -4.97)) for px, py in keel_pts]
    kt = [bm.verts.new((px, py, -4.42)) for px, py in keel_pts]
    if not is_bow:
        kb.reverse()
        kt.reverse()
    all_faces.append(bm.faces.new(kt))
    all_faces.append(bm.faces.new(list(reversed(kb))))
    for f in all_faces[-2:]:
        f.material_index = M_CREAM
    for idx in range(len(kb)):
        nxt = (idx + 1) % len(kb)
        fs = bm.faces.new((kb[idx], kb[nxt], kt[nxt], kt[idx]))
        fs.material_index = M_CREAM
        all_faces.append(fs)

    project_box_world_uv(bm, all_faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    obj = _finalize_arch_mesh(name, bm, mat_list, sharp_deg=12.0)

    # Colliders: 4 deck slabs around ladder shaft + convex hull for hull/bulwark
    sgn = 1.0 if is_bow else -1.0
    c0 = make_ubx_collider(f"UBX_{name}_00", (sgn * 3.3, 0.0, -0.15), (6.6, 16.0, 0.30), parent=obj)
    c1 = make_ubx_collider(f"UBX_{name}_01", (sgn * 9.8, 0.0, -0.15), (4.0, 11.0, 0.30), parent=obj)
    c2 = make_ubx_collider(f"UBX_{name}_02", (ladder_x_center, 4.5, -0.15), (1.2, 7.8, 0.30), parent=obj)
    c3 = make_ubx_collider(f"UBX_{name}_03", (ladder_x_center, -4.5, -0.15), (1.2, 7.8, 0.30), parent=obj)
    col_verts = []
    for x, hb in stations[::max(1, len(stations) // 4)] + [stations[-1]]:
        for sy in (-1.0, 1.0):
            col_verts.append((x, sy * hb, -4.5))
            col_verts.append((x, sy * hb, 1.10))
    c4 = make_ucx_convex_collider(f"UCX_{name}_04", col_verts[:60], parent=obj)
    return [obj], [c0, c1, c2, c3, c4]


def build_arch_hull_stern(mats: dict[str, bpy.types.Material]):
    stations = [
        (0.0, 10.0),
        (-4.0, 9.7),
        (-8.6, 8.9),
        (-10.8, 7.6),
        (-11.8, 5.8),
        (-12.0, 3.2),
    ]
    return _build_tapered_hull_end("arch_hull_stern", is_bow=False, stations=stations, ladder_x_center=-7.25, mats=mats)


def build_arch_hull_bow(mats: dict[str, bpy.types.Material]):
    stations = [
        (0.0, 10.0),
        (3.5, 9.3),
        (6.5, 8.0),
        (8.6, 6.7),
        (10.4, 4.4),
        (11.6, 1.9),
        (12.0, 0.15),
    ]
    return _build_tapered_hull_end("arch_hull_bow", is_bow=True, stations=stations, ladder_x_center=7.25, mats=mats)


# ---------------------------------------------------------------------------
# 4. arch_walkway_lvl2_4m (4.0 x 2.5 x 4.05m, X: 0..4, Y: 0..2.5, Z: 0..4.05)
# ---------------------------------------------------------------------------
def build_arch_walkway_lvl2_4m(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_TEAK], mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL], mats[MAT_TERRACOTTA]]
    M_TEAK, M_CREAM, M_TEAL, M_TERRA = 0, 1, 2, 3

    bm = bmesh.new()
    faces = []
    # Stacked flush 4.0m segments separated by 1.5mm in Z (> eps, < tol -> zero coplanar, zero gaps, exact 4.0m joints!)
    faces += add_box_bounds(bm, 0.0, 4.0, 2.18, 2.50, 0.0, 2.698, M_CREAM)       # lower hull wall
    faces += add_box_bounds(bm, 0.0, 4.0, 2.18, 2.50, 3.002, 3.918, M_CREAM)     # upper gunwale parapet
    faces += add_box_bounds(bm, 0.0, 4.0, 2.16, 2.52, 3.920, 4.050, M_TEAL)      # dusty-teal top handrail
    # Full-width Level 2 deck slab (Y: 0.0..2.50, Z: 2.700..3.000) with terracotta outer fascia face!
    slab = add_box_bounds(bm, 0.0, 4.0, 0.0, 2.50, 2.700, 3.000, M_CREAM)
    for f in slab:
        if f.normal.y > 0.9:
            f.material_index = M_TERRA
    for f in slab:
        if f.normal.z > 0.9:
            f.material_index = M_TEAK
    faces.extend(slab)

    project_box_world_uv(bm, faces)
    obj = _finalize_arch_mesh("arch_walkway_lvl2_4m", bm, mat_list, sharp_deg=32.0)

    c0 = make_ubx_collider("UBX_arch_walkway_lvl2_4m_00", (2.0, 1.25, 2.85), (4.0, 2.50, 0.30), parent=obj)
    c1 = make_ubx_collider("UBX_arch_walkway_lvl2_4m_01", (2.0, 2.34, 2.025), (4.0, 0.32, 4.05), parent=obj)
    return [obj], [c0, c1]


# ---------------------------------------------------------------------------
# 5. arch_railing_teal_4m (4.0 x 0.25 x 1.05m, matches map03 foreground!)
# ---------------------------------------------------------------------------
def build_arch_railing_teal_4m(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_STUCCO_TEAL], mats[MAT_STUCCO_CREAM], mats[MAT_TRIM]]
    M_TEAL, M_CREAM, M_TRIM = 0, 1, 2

    bm = bmesh.new()
    # Cream stucco knee wall (X: 0..4.0, Y: 0.02..0.23, Z: 0.0..0.60)
    knee = add_box_bounds(bm, 0.0, 4.0, 0.02, 0.23, 0.0, 0.60, M_CREAM)
    project_box_world_uv(bm, knee)
    # Map inner walkway-facing face (Y=0.23) AND Main-Deck-facing face (Y=0.02) to 2A_triangle_band (matches map03!)
    u0, u1, v0, v1 = trim_cell_inner("2A_triangle_band", pad_px=8)
    for f in knee:
        if abs(f.normal.y) > 0.9:
            f.material_index = M_TRIM
            _set_uv_rect(bm, [f], u0, u0 + (u1 - u0) * 0.625, v0, v1, axis="xz")

    # 3 vertical stanchion posts (X = 0.14, 2.00, 3.86; Z: 0.59..0.93)
    posts = []
    for px in (0.14, 2.00, 3.86):
        posts += add_box(bm, (px, 0.125, 0.76), (0.16, 0.18, 0.34), M_CREAM)
    # Chunky weathered dusty-teal top handrail (X: 0..4.0, Y: 0.0..0.25, Z: 0.92..1.05)
    rail = add_box_bounds(bm, 0.0, 4.0, 0.0, 0.25, 0.92, 1.05, M_TEAL)
    project_box_world_uv(bm, posts + rail)

    obj = _finalize_arch_mesh("arch_railing_teal_4m", bm, mat_list, sharp_deg=32.0)
    col = make_ubx_collider("UBX_arch_railing_teal_4m_00", (2.0, 0.125, 0.525), (4.0, 0.25, 1.05), parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# 6. arch_railing_open_4m (4.0 x 0.15 x 1.05m, coastal balcony rail)
# ---------------------------------------------------------------------------
def build_arch_railing_open_4m(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_STUCCO_CREAM], mats[MAT_METAL]]
    M_CREAM, M_METAL = 0, 1

    bm = bmesh.new()
    faces = []
    # Low cream stucco curb (X: 0..4.0, Y: -0.075..+0.075, Z: 0.0..0.15)
    faces += add_box_bounds(bm, 0.0, 4.0, -0.075, 0.075, 0.0, 0.15, M_CREAM)
    # 4 vertical stanchion posts (Z: 0.14..0.97)
    for px in (0.12, 1.37, 2.63, 3.88):
        faces += add_box(bm, (px, 0.0, 0.555), (0.09, 0.09, 0.83), M_CREAM)
    # 2 sleek horizontal marine steel mid-rails (stepped inset from posts -> zero coplanar overlap)
    for zr in (0.44, 0.70):
        faces += add_box_bounds(bm, 0.005, 3.995, -0.03, 0.03, zr - 0.025, zr + 0.025, M_METAL)
    # Top cream stucco handrail (Z: 0.96..1.05)
    faces += add_box_bounds(bm, 0.0, 4.0, -0.075, 0.075, 0.96, 1.05, M_CREAM)

    project_box_world_uv(bm, faces)
    obj = _finalize_arch_mesh("arch_railing_open_4m", bm, mat_list, sharp_deg=32.0)
    col = make_ubx_collider("UBX_arch_railing_open_4m_00", (2.0, 0.0, 0.525), (4.0, 0.15, 1.05), parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# 7. arch_stair_exterior (4.50 x 2.40 x 3.00m, 15 steps 0.20x0.30m = 33.69 deg)
# ---------------------------------------------------------------------------
def build_arch_stair_exterior(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_TIMBER], mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL]]
    M_TIMB, M_CREAM, M_TEAL = 0, 1, 2

    bm = bmesh.new()
    faces = []
    n_steps = 15
    rise, tread = 0.20, 0.30
    half_w = 1.04  # 2.08m clear stair walk width between 0.16m curbs -> 2.40m total width

    # Solid convex triangular stair carriage (X: 0..4.5, Y: -1.035..+1.035, Z: 0..2.94)
    car_pts = [(0.0, 0.0), (4.50, 0.0), (4.50, 2.94)]
    cs = [bm.verts.new((x, -1.035, z)) for (x, z) in car_pts]
    cn = [bm.verts.new((x, 1.035, z)) for (x, z) in car_pts]
    for k in range(3):
        nk = (k + 1) % 3
        f = bm.faces.new((cs[k], cs[nk], cn[nk], cn[k]))
        f.material_index = M_CREAM
        faces.append(f)
    fcs = bm.faces.new(list(reversed(cs)))
    fcn = bm.faces.new(cn)
    fcs.material_index = M_CREAM
    fcn.material_index = M_CREAM
    faces.extend([fcs, fcn])

    # 15 crisp solid convex step treads (each stepped 2mm in Y alternately -> zero coplanar overlap with carriage or neighbors)
    for i in range(n_steps):
        x0 = i * tread
        x1 = (i + 1) * tread
        z_top = (i + 1) * rise
        z_bot = max(0.002, i * rise - 0.14)
        dy = 1.040 if (i % 2 == 0) else 1.038
        step_f = add_box_bounds(bm, x0, x1 + 0.015, -dy, dy, z_bot, z_top, M_CREAM)
        for sf in step_f:
            if sf.normal.z > 0.9:
                sf.material_index = M_TIMB
        faces.extend(step_f)

    # Left & Right sloped cream stucco stringer curbs + dusty-teal top handrails (Y: +-1.04..+-1.20)
    curb_prof = [
        (0.0, 0.0),
        (0.0, 0.85),
        (4.50, 3.85),
        (4.50, 0.0),
    ]
    rail_prof = [
        (-0.02, 0.84),
        (-0.02, 0.96),
        (4.52, 3.96),
        (4.52, 3.84),
    ]
    for sy in (-1.0, 1.0):
        y_in = sy * 1.035 if sy > 0 else -1.20
        y_out = sy * 1.20 if sy > 0 else -1.035
        # Curb polygon
        vs0 = [bm.verts.new((x, y_in, z)) for (x, z) in curb_prof]
        vs1 = [bm.verts.new((x, y_out, z)) for (x, z) in curb_prof]
        for k in range(4):
            nk = (k + 1) % 4
            f = bm.faces.new((vs0[k], vs0[nk], vs1[nk], vs1[k]))
            f.material_index = M_CREAM
            faces.append(f)
        f0 = bm.faces.new(list(reversed(vs0)))
        f1 = bm.faces.new(vs1)
        f0.material_index = M_CREAM
        f1.material_index = M_CREAM
        faces.extend([f0, f1])
        # Handrail cap slightly proud by 1.5cm on Y -> zero coplanar overlap!
        ry0 = y_in - 0.015
        ry1 = y_out + 0.015
        vr0 = [bm.verts.new((x, ry0, z)) for (x, z) in rail_prof]
        vr1 = [bm.verts.new((x, ry1, z)) for (x, z) in rail_prof]
        for k in range(4):
            nk = (k + 1) % 4
            f = bm.faces.new((vr0[k], vr0[nk], vr1[nk], vr1[k]))
            f.material_index = M_TEAL
            faces.append(f)
        fr0 = bm.faces.new(list(reversed(vr0)))
        fr1 = bm.faces.new(vr1)
        fr0.material_index = M_TEAL
        fr1.material_index = M_TEAL
        faces.extend([fr0, fr1])

    project_box_world_uv(bm, faces)
    obj = _finalize_arch_mesh("arch_stair_exterior", bm, mat_list, sharp_deg=32.0)

    c_ramp = make_ramp_collider("UCX_arch_stair_exterior_RAMP", 0.0, 4.50, -1.04, 1.04, 0.0, 3.00, parent=obj)
    c_s = make_ubx_collider("UBX_arch_stair_exterior_01", (2.25, -1.12, 1.92), (4.50, 0.16, 3.85), parent=obj)
    c_n = make_ubx_collider("UBX_arch_stair_exterior_02", (2.25, 1.12, 1.92), (4.50, 0.16, 3.85), parent=obj)
    return [obj], [c_ramp, c_s, c_n]


# ---------------------------------------------------------------------------
# 8. arch_hatch_coaming (6.0 x 2.5 x 4.0m, Z: -3.0..+0.95, 15 steps 0.20x0.28m)
# ---------------------------------------------------------------------------
def build_arch_hatch_coaming(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL], mats[MAT_TIMBER], mats[MAT_METAL], mats[MAT_TRIM]]
    M_CREAM, M_TEAL, M_TIMB, M_METAL, M_TRIM = 0, 1, 2, 3, 4

    bm = bmesh.new()
    faces = []
    n_steps = 15
    rise, tread = 0.20, 0.28  # 4.20m horizontal run (X: -3.0..+1.2), 35.54 deg slope

    # 1. Bottom landing slab (X: -3.0..+3.0, Y: -1.08..+1.08, Z: -3.15..-3.00) + convex descending stair carriage
    land = add_box_bounds(bm, -2.990, 2.990, -1.08, 1.08, -3.15, -3.00, M_CREAM)
    for lf in land:
        if lf.normal.z > 0.9:
            lf.material_index = M_TIMB
    faces.extend(land)

    # Convex triangular undercarriage embedded 4mm cleanly inside landing & walls (zero coplanar X=-3 or Z=-3)
    hcar = [(-2.992, -3.04), (1.19, -3.04), (-2.992, -0.10)]
    hs = [bm.verts.new((x, -1.066, z)) for (x, z) in hcar]
    hn = [bm.verts.new((x, 1.066, z)) for (x, z) in hcar]
    for k in range(3):
        nk = (k + 1) % 3
        f = bm.faces.new((hs[k], hs[nk], hn[nk], hn[k]))
        f.material_index = M_CREAM
        faces.append(f)
    fhs = bm.faces.new(list(reversed(hs)))
    fhn = bm.faces.new(hn)
    fhs.material_index = M_CREAM
    fhn.material_index = M_CREAM
    faces.extend([fhs, fhn])

    # 14 elevated descending step treads (Z = -0.20 .. -2.80) + 15th riser onto Z = -3.00 bottom landing (zero coplanar at Z=-3.0!)
    for i in range(n_steps - 1):
        x_a = -3.0 + i * tread
        x_b = -3.0 + (i + 1) * tread
        z_top = -(i + 1) * rise
        z_bot = -3.06 if i == n_steps - 2 else max(-2.992, z_top - 0.24)
        dy = 1.074 if (i % 2 == 0) else 1.070
        x_start = -2.996 if i == 0 else x_a - 0.012
        sf = add_box_bounds(bm, x_start, x_b, -dy, dy, z_bot, z_top, M_CREAM)
        for face in sf:
            if face.normal.z > 0.9:
                face.material_index = M_TIMB
        faces.extend(sf)

    # 2. Coaming parapet walls (Z: -3.0..+0.88) + dusty-teal top cap (Z: +0.87..+0.96)
    # South wall full length (X: -3.0..+3.0, Y: -1.25..-1.07, Z: -3.12..+0.88)
    w_south = add_box_bounds(bm, -3.0, 3.0, -1.25, -1.07, -3.12, 0.88, M_CREAM)
    # North wall upper coaming full length (Z: -0.30..+0.88), below-deck section ONLY on X: -3.0..+1.0 (portal open at X:+1..+3!)
    w_north_top = add_box_bounds(bm, -3.0, 3.0, 1.07, 1.25, -0.30, 0.88, M_CREAM)
    w_north_sub = add_box_bounds(bm, -2.996, 1.0, 1.082, 1.242, -3.115, -0.292, M_CREAM)
    # East end wall (X: 2.82..3.00, Y: -1.08..+1.08, Z: -3.10..+0.875)
    w_east = add_box_bounds(bm, 2.82, 2.996, -1.068, 1.068, -3.10, 0.872, M_CREAM)
    faces.extend(w_south + w_north_top + w_north_sub + w_east)

    # Dusty-teal coaming parapet caps on South, North, and East (West open!)
    cap_s = add_box_bounds(bm, -3.02, 3.02, -1.28, -1.04, 0.875, 0.96, M_TEAL)
    cap_n = add_box_bounds(bm, -3.02, 3.02, 1.04, 1.28, 0.875, 0.96, M_TEAL)
    cap_e = add_box_bounds(bm, 2.80, 3.015, -1.045, 1.045, 0.878, 0.957, M_TEAL)
    faces.extend(cap_s + cap_n + cap_e)

    project_box_world_uv(bm, faces)

    # Apply 2A_triangle_band on upper visible inner/outer coaming wall faces (matches map03 & ref02!)
    u0_2a, u1_2a, v0_2a, v1_2a = trim_cell_inner("2A_triangle_band", pad_px=8)
    for f in w_north_top + w_south:
        if abs(f.normal.y) > 0.9 and f.calc_center_median().z > -1.0:
            f.material_index = M_TRIM
            _set_uv_rect(bm, [f], u0_2a, u1_2a, v0_2a, v1_2a, axis="xz")

    # 3. Center metal handrail dividing stairwell (matches map03 & ref02!)
    rail_p0 = Vector((-2.80, 0.0, 0.82))
    rail_p1 = Vector((1.20, 0.0, -2.05))
    rvec = rail_p1 - rail_p0
    rrot = rvec.to_track_quat("X", "Z").to_euler()
    metal_parts = []
    metal_parts += add_box(bm, (rail_p0 + rail_p1) * 0.5, (rvec.length + 0.06, 0.065, 0.065), M_METAL, rot_euler=rrot)
    for t in (0.04, 0.50, 0.96):
        pt = rail_p0.lerp(rail_p1, t)
        metal_parts += add_box(bm, (pt.x, 0.0, pt.z - 0.52), (0.055, 0.055, 1.04), M_METAL)
    project_box_world_uv(bm, metal_parts)

    # 4. Warm emissive amber bulkhead lamp under East inner lip (matches map03 & ref02!)
    lamp_housing = add_box(bm, (2.78, 0.0, -0.45), (0.10, 0.72, 0.18), M_METAL)
    project_box_world_uv(bm, lamp_housing)
    lamp_lens = add_box(bm, (2.72, 0.0, -0.45), (0.05, 0.60, 0.11), M_TRIM)
    u0_l, u1_l, v0_l, v1_l = trim_cell_inner("3B_lamp", pad_px=8)
    _set_uv_rect(bm, lamp_lens, u0_l, u1_l, v0_l, v1_l, axis="yz")

    obj = _finalize_arch_mesh("arch_hatch_coaming", bm, mat_list, sharp_deg=32.0)

    c0 = make_ubx_collider("UBX_arch_hatch_coaming_00", (0.0, -1.16, 0.45), (6.0, 0.18, 0.95), parent=obj)
    c1 = make_ubx_collider("UBX_arch_hatch_coaming_01", (0.0, 1.16, 0.45), (6.0, 0.18, 0.95), parent=obj)
    c2 = make_ubx_collider("UBX_arch_hatch_coaming_02", (2.91, 0.0, -1.05), (0.18, 2.50, 4.00), parent=obj)
    # Smooth descending stair ramp collider (X: -3.0 at Z=0.0 down to X:+1.2 at Z=-3.0)
    c_ramp = make_ramp_collider("UCX_arch_hatch_coaming_RAMP", 1.20, -3.00, -1.08, 1.08, -3.00, 0.00, parent=obj)
    return [obj], [c0, c1, c2, c_ramp]


# ---------------------------------------------------------------------------
# 9. arch_terrace_underpass_bay (5.0 x 15.0 x 3.0m, twin midship arches + staggered spawn portal)
# ---------------------------------------------------------------------------
def build_arch_terrace_underpass_bay(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL], mats[MAT_TEAK], mats[MAT_TERRACOTTA]]
    M_CREAM, M_TEAL, M_TEAK, M_TERRA = 0, 1, 2, 3

    bm = bmesh.new()
    faces = []

    # 1. Level 2 Terrace Deck Slab (X: -2.5..+2.5, Y: -7.5..+7.5, Z: 2.70..3.00)
    # Teak deck top surface + cream soffit (2.70m headroom) + teal fascia trim band
    slab = add_box_bounds(bm, -2.50, 2.50, -7.50, 7.50, 2.70, 3.00, M_CREAM)
    for f in slab:
        if f.normal.z > 0.9:
            f.material_index = M_TEAK
        elif abs(f.normal.x) > 0.9:
            f.material_index = M_TEAL
    faces.extend(slab)

    # 2. Midship-facing bulkhead wall (X: +1.85..+2.50, Z: 0.0..2.705) with twin 2.40m x 2.40m arches at Y=+-3.4
    # Center pier (Y: -2.20..+2.20), outer piers (Y: -7.50..-4.60 and +4.60..+7.50), arch lintels (Z: 2.40..2.705)
    faces += add_box_bounds(bm, 1.85, 2.495, -2.20, 2.20, 0.0, 2.705, M_CREAM)
    faces += add_box_bounds(bm, 1.85, 2.495, -7.495, -4.60, 0.0, 2.705, M_CREAM)
    faces += add_box_bounds(bm, 1.85, 2.495, 4.60, 7.495, 0.0, 2.705, M_CREAM)
    # Arch lintels above twin portals (stepped 3mm in X -> zero coplanar overlap with piers!)
    for sy in (-1.0, 1.0):
        yc0, yc1 = (2.18, 4.62) if sy > 0 else (-4.62, -2.18)
        faces += add_box_bounds(bm, 1.855, 2.490, yc0, yc1, 2.40, 2.702, M_CREAM)

    # 3. Spawn-facing bulkhead wall (X: -2.495..-1.85, Z: 0.0..2.705) with staggered central 3.00m portal (Y: -1.5..+1.5)
    # Guarantees 0 direct Spawn A <-> Spawn B LOS rays while keeping >= 2.4m wide doorways everywhere!
    faces += add_box_bounds(bm, -2.495, -1.85, -7.495, -1.50, 0.0, 2.705, M_CREAM)
    faces += add_box_bounds(bm, -2.495, -1.85, 1.50, 7.495, 0.0, 2.705, M_CREAM)
    faces += add_box_bounds(bm, -2.490, -1.855, -1.52, 1.52, 2.40, 2.702, M_CREAM)

    # Decorative terracotta plinth trim along base of midship piers (Z: 0.0..0.32, proud 2cm -> zero coplanar)
    faces += add_box_bounds(bm, 2.48, 2.52, -2.18, 2.18, 0.004, 0.32, M_TERRA)
    faces += add_box_bounds(bm, 2.48, 2.52, -7.46, -4.62, 0.004, 0.32, M_TERRA)
    faces += add_box_bounds(bm, 2.48, 2.52, 4.62, 7.46, 0.004, 0.32, M_TERRA)

    project_box_world_uv(bm, faces)
    obj = _finalize_arch_mesh("arch_terrace_underpass_bay", bm, mat_list, sharp_deg=32.0)

    c0 = make_ubx_collider("UBX_arch_terrace_underpass_bay_00", (2.175, 0.0, 1.35), (0.65, 4.40, 2.70), parent=obj)
    c1 = make_ubx_collider("UBX_arch_terrace_underpass_bay_01", (2.175, -6.05, 1.35), (0.65, 2.90, 2.70), parent=obj)
    c2 = make_ubx_collider("UBX_arch_terrace_underpass_bay_02", (2.175, 6.05, 1.35), (0.65, 2.90, 2.70), parent=obj)
    c3 = make_ubx_collider("UBX_arch_terrace_underpass_bay_03", (-2.175, -4.50, 1.35), (0.65, 6.00, 2.70), parent=obj)
    c4 = make_ubx_collider("UBX_arch_terrace_underpass_bay_04", (-2.175, 4.50, 1.35), (0.65, 6.00, 2.70), parent=obj)
    c5 = make_ubx_collider("UBX_arch_terrace_underpass_bay_05", (0.0, 0.0, 2.85), (5.00, 15.0, 0.30), parent=obj)
    return [obj], [c0, c1, c2, c3, c4, c5]


# ---------------------------------------------------------------------------
# 10. arch_planter_pedestal (1.20 x 1.20 x 0.45m)
# ---------------------------------------------------------------------------
def build_arch_planter_pedestal(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL]]
    bm = bmesh.new()
    faces = []
    faces += add_box(bm, (0.0, 0.0, 0.18), (1.16, 1.16, 0.36), 0)
    faces += add_box(bm, (0.0, 0.0, 0.402), (1.22, 1.22, 0.096), 1)  # embeds 4mm into base -> zero coplanar
    project_box_world_uv(bm, faces)
    obj = _finalize_arch_mesh("arch_planter_pedestal", bm, mat_list, sharp_deg=32.0)
    col = make_ubx_collider("UBX_arch_planter_pedestal_00", (0.0, 0.0, 0.225), (1.20, 1.20, 0.45), parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# 11. arch_water_plane (900 x 900m stylized coastal ocean plane, 512 tris)
# ---------------------------------------------------------------------------
def _get_or_create_water_material() -> bpy.types.Material:
    name = "MAT_Water_Coastal"
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not getattr(mat, "node_tree", None):
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = hex_to_linear(PALETTE["water_coastal"])
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["IOR"].default_value = 1.333
    # Subtle stylized procedural wave ripple bump for Blender renders (Unity swaps to URP water shader)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 120.0
    noise.inputs["Detail"].default_value = 3.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.04
    bump.inputs["Strength"].default_value = 0.30
    nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_arch_water_plane(mats: dict[str, bpy.types.Material]):
    water_mat = _get_or_create_water_material()
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new(UV_TEX_NAME)

    # Concentric radial rings around the exact tapered yacht hull footprint at waterline Z=-1.80
    # Inner ring sits strictly inside outer hull walls (keeps Engine Room & Hatch dry with zero exterior ocean gap!)
    inner_poly = [
        (-25.0, -3.2),
        (-23.2, -7.2),
        (-14.0, -9.2),
        (14.0, -9.2),
        (20.5, -6.8),
        (24.8, -1.6),
        (24.8, 1.6),
        (20.5, 6.8),
        (14.0, 9.2),
        (-14.0, 9.2),
        (-23.2, 7.2),
        (-25.0, 3.2),
    ]
    # Concentric ring scales from hull perimeter out to 450m radius (4 rings x 12 verts = 96 tris, subdivided cleanly)
    ring_radii = [
        inner_poly,
        [(x * 1.45, y * 1.80) for x, y in inner_poly],
        [(x * 3.0, y * 5.0) for x, y in inner_poly],
        [(x * 8.0, y * 18.0) for x, y in inner_poly],
        [(math.cos(ang) * 450.0, math.sin(ang) * 450.0) for ang in [math.atan2(y, x) for x, y in inner_poly]],
    ]
    # Build 12-gon concentric rings, subdivide once along radial & angular edges (~384 tris, crisp horizon!)
    v_rings = [[bm.verts.new((px, py, 0.0)) for px, py in ring] for ring in ring_radii]
    n = len(inner_poly)
    for r_idx in range(len(v_rings) - 1):
        r0, r1 = v_rings[r_idx], v_rings[r_idx + 1]
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((r0[i], r1[i], r1[j], r0[j]))
            f.material_index = 0
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv_layer].uv = ((co.x + 450.0) / 900.0, (co.y + 450.0) / 900.0)

    obj = _finalize_arch_mesh("arch_water_plane", bm, [water_mat], sharp_deg=0.0, use_modifiers=False)
    return [obj], []


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    ensure_output_dirs()
    builders = [
        ("arch_hull_midship", build_arch_hull_midship, None, True),
        ("arch_hull_stern", build_arch_hull_stern, None, True),
        ("arch_hull_bow", build_arch_hull_bow, None, True),
        ("arch_walkway_lvl2_4m", build_arch_walkway_lvl2_4m, 0.0, True),
        ("arch_railing_teal_4m", build_arch_railing_teal_4m, 0.0, True),
        ("arch_railing_open_4m", build_arch_railing_open_4m, 0.0, True),
        ("arch_stair_exterior", build_arch_stair_exterior, 0.0, True),
        ("arch_hatch_coaming", build_arch_hatch_coaming, None, True),
        ("arch_terrace_underpass_bay", build_arch_terrace_underpass_bay, 0.0, True),
        ("arch_planter_pedestal", build_arch_planter_pedestal, 0.0, True),
        ("arch_water_plane", build_arch_water_plane, None, False),
    ]

    reports = {}
    all_ok = True

    for asset_id, builder, ground, do_shading in builders:
        clear_scene()
        mats = append_shared_materials()
        render_objs, collider_objs = builder(mats)
        out_fbx = ARCH_OUT_DIR / f"{asset_id}.fbx"
        rep = audit_and_export_unity_fbx(
            asset_id=asset_id,
            render_objs=render_objs,
            collider_objs=collider_objs,
            out_fbx_path=out_fbx,
            ground=ground,
            run_shading_audit=do_shading,
        )
        reports[asset_id] = rep
        asset_ok = rep["audit_pass"] and rep["shading_pass"] and rep["round_trip_pass"]
        if not asset_ok:
            all_ok = False
        print(
            f"[WP2] {asset_id}: tris={rep['lod0_tris']} fbx_kb={rep['fbx_bytes']//1024} "
            f"audit={rep['audit_pass']} shading={rep['shading_pass']} rt={rep['round_trip_pass']} "
            f"errs={rep['audit_errors']} sh_v={rep['shading_verdict']} rt_d={rep['round_trip_diffs']}",
            flush=True,
        )

    summary = {
        "gate": "wp2_hull_decks",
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
    report_out = REPORTS_DIR / "wp2_hull_decks_report.json"
    report_out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("WP2_RESULT=" + json.dumps({"all_passed": all_ok, "report": str(report_out)}), flush=True)
    if not all_ok:
        sys.exit(2)


if __name__ == "__main__":
    main()
