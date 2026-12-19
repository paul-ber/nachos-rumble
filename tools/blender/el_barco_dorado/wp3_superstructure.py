"""WP3: Bow Bridge Superstructure, Wheelhouse & Mast, Aft Balcony Pergola, and Walkway Canopies (4 assets)."""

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
    make_ucx_convex_collider,
)
from lib.uv_utils import (  # noqa: E402
    build_lightmap_uvs,
    project_box_world_uv,
)

ensure_skill_paths()
import bx_hardsurface as HS  # noqa: E402

ARCH_OUT_DIR = MESHES_DIR / "Architecture"


def _set_uv_rect(bm: bmesh.types.BMesh, faces, u0: float, u1: float, v0: float, v1: float, axis: str = "auto", flip_u: bool = False) -> None:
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
            lu = (pa - min_a) / span_a
            if flip_u:
                lu = 1.0 - lu
            lv = (pb - min_b) / span_b
            loop[uv_layer].uv = (u0 + lu * du, v0 + lv * dv)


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
# 1. hero_bow_bridge_cabin (5.0 x 12.0 x 3.30m, matches ref01_bow_bridge_isolated)
# ---------------------------------------------------------------------------
def build_hero_bow_bridge_cabin(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL], mats[MAT_TERRACOTTA], mats[MAT_TRIM], mats[MAT_TEAK]]
    M_CREAM, M_TEAL, M_TERRA, M_TRIM, M_TEAK = 0, 1, 2, 3, 4

    bm = bmesh.new()
    faces = []

    # 1. Interior teak floor slab (X: -2.20..+2.20, Y: -5.60..+5.60, Z: 0.0..0.06)
    floor = add_box_bounds(bm, -2.20, 2.20, -5.60, 5.60, 0.0, 0.06, M_TEAK)
    faces.extend(floor)

    # 2. West Front Facade (X: -2.50..-1.95) framing wide 3.6m open entry (Y: -1.8..+1.8, Z: 0..2.25)
    # Left & right thick piers with dusty-teal mid-band & terracotta base plinth matching ref01!
    for sy in (-1.0, 1.0):
        y0, y1 = (1.80, 5.95) if sy > 0 else (-5.95, -1.80)
        faces += add_box_bounds(bm, -2.48, -1.96, y0, y1, 0.002, 0.42, M_TERRA)   # terracotta plinth
        faces += add_box_bounds(bm, -2.50, -1.95, y0, y1, 0.422, 1.98, M_TEAL)    # dusty-teal body
        faces += add_box_bounds(bm, -2.52, -1.95, y0, y1, 1.982, 2.548, M_CREAM)  # cream upper frieze

    # 3. North & South Side Walls (Y: +-5.55..+-6.00) with playable firing windows (1.10m waist sill, 2.20m lintel)
    for sy in (-1.0, 1.0):
        ya, yb = (5.55, 6.00) if sy > 0 else (-6.00, -5.55)
        # Lower sill wall (Z: 0.004..1.10) across X: -1.94..+2.45
        faces += add_box_bounds(bm, -1.94, 2.45, ya, yb, 0.004, 0.41, M_TERRA)
        faces += add_box_bounds(bm, -1.94, 2.45, ya, yb, 0.412, 1.10, M_TEAL)
        # Center window mullion pier (X: -0.15..+0.45) & East corner pier (X: +1.95..+2.48)
        faces += add_box_bounds(bm, -0.15, 0.45, ya + 0.01, yb - 0.01, 1.102, 2.22, M_TEAL)
        faces += add_box_bounds(bm, 1.95, 2.48, ya + 0.005, yb - 0.005, 1.102, 2.22, M_TEAL)
        # Upper lintel band above windows (Z: 2.222..2.55)
        faces += add_box_bounds(bm, -1.93, 2.45, ya - 0.01, yb + 0.01, 2.222, 2.544, M_CREAM)

    # 4. East Rear Wall (X: +1.96..+2.50, Y: -5.54..+5.54) with twin firing window slots (sill 1.10m)
    faces += add_box_bounds(bm, 1.96, 2.50, -5.54, 5.54, 0.003, 0.415, M_TERRA)
    faces += add_box_bounds(bm, 1.96, 2.50, -5.54, 5.54, 0.418, 1.10, M_TEAL)
    # 3 vertical piers leaving two 2.4m wide East windows at Y = +-2.7
    for py0, py1 in ((-5.54, -3.90), (-1.40, 1.40), (3.90, 5.54)):
        faces += add_box_bounds(bm, 1.965, 2.495, py0, py1, 1.102, 2.218, M_TEAL)
    faces += add_box_bounds(bm, 1.955, 2.505, -5.53, 5.53, 2.222, 2.540, M_CREAM)

    # 5. Iconic Curved Cream Stucco Overhanging West Brow Arch with Recessed 9-Ray Sunburst (matches ref01 & map03!)
    # Faceted arch spanning Y: -5.95..+5.95, X: -2.68..-1.92, rising cleanly from Z=2.20 at edges to Z=3.18 at crown
    # Built as a solid extruded 6-segment arched pediment (strictly convex vertical strips -> 0 concave n-gons!)
    brow_ys = (-6.05, -4.40, -2.40, 0.0, 2.40, 4.40, 6.05)
    brow_zs_top = (2.56, 2.86, 3.12, 3.24, 3.12, 2.86, 2.56)
    brow_zs_bot = (2.22, 2.28, 2.34, 2.36, 2.34, 2.28, 2.22)
    x_front, x_back = -2.68, -1.90
    brow_faces = []
    for i in range(len(brow_ys) - 1):
        ya, yb = brow_ys[i], brow_ys[i + 1]
        zba, zbb = brow_zs_bot[i], brow_zs_bot[i + 1]
        zta, ztb = brow_zs_top[i], brow_zs_top[i + 1]
        # Inset each prism 1mm in X alternately to avoid any internal shared Y plane? Better: build one unified extruded strip!
        # Let's build 6 segments sharing vertices cleanly along Y!
    v_fb = [bm.verts.new((x_front, y, zb)) for y, zb in zip(brow_ys, brow_zs_bot)]
    v_ft = [bm.verts.new((x_front, y, zt)) for y, zt in zip(brow_ys, brow_zs_top)]
    v_bb = [bm.verts.new((x_back, y, zb)) for y, zb in zip(brow_ys, brow_zs_bot)]
    v_bt = [bm.verts.new((x_back, y, zt)) for y, zt in zip(brow_ys, brow_zs_top)]
    for i in range(len(brow_ys) - 1):
        # West front face (facing -X)
        ff = bm.faces.new((v_fb[i + 1], v_fb[i], v_ft[i], v_ft[i + 1]))
        # East back face (facing +X)
        fb = bm.faces.new((v_bb[i], v_bb[i + 1], v_bt[i + 1], v_bt[i]))
        # Top arch crest
        ft = bm.faces.new((v_ft[i], v_bt[i], v_bt[i + 1], v_ft[i + 1]))
        # Bottom arch soffit
        fbot = bm.faces.new((v_fb[i], v_fb[i + 1], v_bb[i + 1], v_bb[i]))
        for f in (ff, fb, ft, fbot):
            f.material_index = M_CREAM
            brow_faces.append(f)
    # Close South (i=0) and North (i=-1) arch end caps
    fe0 = bm.faces.new((v_fb[0], v_bb[0], v_bt[0], v_ft[0]))
    fe1 = bm.faces.new((v_bb[-1], v_fb[-1], v_ft[-1], v_bt[-1]))
    for f in (fe0, fe1):
        f.material_index = M_CREAM
        brow_faces.append(f)
    faces.extend(brow_faces)

    # Dedicated raised emblem plaque centered on West brow arch (Y: -1.85..+1.85, Z: 2.34..3.18, proud 3cm at X=-2.71..-2.66)
    # Mapped 1:1 to 3A_sunburst so the 9-ray terracotta-gold sunburst pops unmistakably from map03!
    sun_plaque = add_box_bounds(bm, -2.72, -2.65, -1.75, 1.75, 2.36, 3.12, M_CREAM)
    project_box_world_uv(bm, faces + sun_plaque)
    u0_s, u1_s, v0_s, v1_s = trim_cell_inner("3A_sunburst", pad_px=8)
    for f in sun_plaque:
        if f.normal.x < -0.9:
            f.material_index = M_TRIM
            _set_uv_rect(bm, [f], u0_s, u1_s, v0_s, v1_s, axis="yz", flip_u=True)

    # 6. Faceted Domed Terracotta Cabin Roof Crown with vertical fascia lip (90 deg dihedral at base -> 0 folded faces!)
    r_bot = [
        bm.verts.new((-1.89, -6.03, 2.548)),
        bm.verts.new((2.54, -6.03, 2.548)),
        bm.verts.new((2.54, 6.03, 2.548)),
        bm.verts.new((-1.89, 6.03, 2.548)),
    ]
    r_eave = [
        bm.verts.new((-1.89, -6.03, 2.74)),
        bm.verts.new((2.54, -6.03, 2.74)),
        bm.verts.new((2.54, 6.03, 2.74)),
        bm.verts.new((-1.89, 6.03, 2.74)),
    ]
    r_mid = [
        bm.verts.new((-1.55, -5.05, 3.08)),
        bm.verts.new((2.15, -5.05, 3.08)),
        bm.verts.new((2.15, 5.05, 3.08)),
        bm.verts.new((-1.55, 5.05, 3.08)),
    ]
    r_top = [
        bm.verts.new((-1.10, -3.85, 3.30)),
        bm.verts.new((1.80, -3.85, 3.30)),
        bm.verts.new((1.80, 3.85, 3.30)),
        bm.verts.new((-1.10, 3.85, 3.30)),
    ]
    roof_faces = []
    for k in range(4):
        nk = (k + 1) % 4
        f0 = bm.faces.new((r_bot[k], r_bot[nk], r_eave[nk], r_eave[k]))
        f1 = bm.faces.new((r_eave[k], r_eave[nk], r_mid[nk], r_mid[k]))
        f2 = bm.faces.new((r_mid[k], r_mid[nk], r_top[nk], r_top[k]))
        f0.material_index = M_TERRA
        f1.material_index = M_TERRA
        f2.material_index = M_TERRA
        roof_faces.extend([f0, f1, f2])
    ft_cap = bm.faces.new(r_top)
    ft_cap.material_index = M_TERRA
    fb_cap = bm.faces.new(list(reversed(r_bot)))
    fb_cap.material_index = M_CREAM
    roof_faces.extend([ft_cap, fb_cap])
    project_box_world_uv(bm, roof_faces)

    obj = _finalize_mesh("hero_bow_bridge_cabin", bm, mat_list, sharp_deg=6.0)

    c0 = make_ubx_collider("UBX_hero_bow_bridge_cabin_00", (-2.22, -3.88, 1.28), (0.55, 4.15, 2.55), parent=obj)
    c1 = make_ubx_collider("UBX_hero_bow_bridge_cabin_01", (-2.22, 3.88, 1.28), (0.55, 4.15, 2.55), parent=obj)
    c2 = make_ubx_collider("UBX_hero_bow_bridge_cabin_02", (0.25, -5.78, 0.55), (4.40, 0.45, 1.10), parent=obj)
    c3 = make_ubx_collider("UBX_hero_bow_bridge_cabin_03", (0.25, 5.78, 0.55), (4.40, 0.45, 1.10), parent=obj)
    c4 = make_ubx_collider("UBX_hero_bow_bridge_cabin_04", (2.23, 0.0, 0.55), (0.54, 11.10, 1.10), parent=obj)
    c5 = make_ubx_collider("UBX_hero_bow_bridge_cabin_05", (2.23, 0.0, 1.66), (0.54, 2.80, 1.12), parent=obj)
    c6 = make_ubx_collider("UBX_hero_bow_bridge_cabin_06", (0.25, 0.0, 2.93), (4.60, 12.0, 0.75), parent=obj)
    return [obj], [c0, c1, c2, c3, c4, c5, c6]


# ---------------------------------------------------------------------------
# 2. hero_bow_wheelhouse_mast (5.2 x 7.4 x 4.50m, matches ref01_bow_bridge_isolated)
# ---------------------------------------------------------------------------
def build_hero_bow_wheelhouse_mast(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_STUCCO_CREAM], mats[MAT_TERRACOTTA], mats[MAT_TRIM], mats[MAT_METAL]]
    M_CREAM, M_TERRA, M_TRIM, M_METAL = 0, 1, 2, 3

    bm = bmesh.new()
    faces = []

    def add_oval_frustum(rx0: float, ry0: float, z0: float, rx1: float, ry1: float, z1: float, segs: int, mat_idx: int):
        r0 = []
        r1 = []
        for i in range(segs):
            ang = (i + 0.5) * (2.0 * math.pi / segs)
            ca, sa = math.cos(ang), math.sin(ang)
            r0.append(bm.verts.new((ca * rx0, sa * ry0, z0)))
            r1.append(bm.verts.new((ca * rx1, sa * ry1, z1)))
        f_list = []
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            f.material_index = mat_idx
            f_list.append(f)
        fb = bm.faces.new(list(reversed(r0)))
        ft = bm.faces.new(r1)
        fb.material_index = mat_idx
        ft.material_index = mat_idx
        f_list.extend([fb, ft])
        return f_list

    # 1. Cream lower wheelhouse sill collar (Z: 0.0..0.30, oval 2.25 x 3.35m)
    faces += add_oval_frustum(2.25, 3.35, 0.0, 2.30, 3.40, 0.30, 16, M_CREAM)

    # 2. 16-segment angled dark tinted observation window ring (Z: 0.295..1.18, flaring outward to 2.55 x 3.65m)
    win_faces = add_oval_frustum(2.22, 3.30, 0.295, 2.48, 3.58, 1.18, 16, M_TRIM)
    u0_g, u1_g, v0_g, v1_g = trim_cell_inner("3B_glass", pad_px=8)
    _set_uv_rect(bm, win_faces, u0_g, u1_g, v0_g, v1_g, axis="auto")

    # 10 angled cream window mullions wrapping around the glass ring (proud 5cm outside glass -> matches ref01!)
    for i in range(10):
        ang = (i + 0.5) * (2.0 * math.pi / 10.0)
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = Vector((ca * 2.25, sa * 3.33, 0.26))
        p1 = Vector((ca * 2.51, sa * 3.62, 1.21))
        vec = p1 - p0
        rot = vec.to_track_quat("Z", "X").to_euler()
        faces += add_box(bm, (p0 + p1) * 0.5, (0.14, 0.14, vec.length + 0.04), M_CREAM, rot_euler=rot)

    # 3. Unified 3-ring Terracotta flared saucer visor cap (Z: 1.17..1.58 -> 90..115 deg dihedrals, 0 folded faces!)
    s_rings = []
    for rx, ry, z in ((2.58, 3.68, 1.17), (2.60, 3.70, 1.34), (1.75, 2.45, 1.58)):
        ring = []
        for i in range(16):
            ang = (i + 0.5) * (2.0 * math.pi / 16)
            ring.append(bm.verts.new((math.cos(ang) * rx, math.sin(ang) * ry, z)))
        s_rings.append(ring)
    for r_i in range(2):
        for i in range(16):
            j = (i + 1) % 16
            f = bm.faces.new((s_rings[r_i][i], s_rings[r_i][j], s_rings[r_i + 1][j], s_rings[r_i + 1][i]))
            f.material_index = M_TERRA
            faces.append(f)
    fb_s = bm.faces.new(list(reversed(s_rings[0])))
    ft_s = bm.faces.new(s_rings[2])
    fb_s.material_index = M_TERRA
    ft_s.material_index = M_TERRA
    faces.extend([fb_s, ft_s])

    # 4. Tapered cream radar mast pedestal & tapered 8-sided mast column (Z: 1.55..3.52)
    faces += add_oval_frustum(1.05, 1.35, 1.55, 0.85, 1.05, 1.88, 8, M_CREAM)
    faces += add_oval_frustum(0.46, 0.52, 1.86, 0.24, 0.26, 3.55, 8, M_CREAM)

    # 5. Twin flared cream horizontal yardarms (lower wider Y: -1.65..+1.65 at Z=2.55, upper Y: -0.95..+0.95 at Z=3.05)
    faces += add_box(bm, (0.0, 0.0, 2.55), (0.28, 3.30, 0.20), M_CREAM)
    faces += add_box(bm, (0.0, 0.0, 3.05), (0.22, 1.90, 0.16), M_CREAM)
    # Subtle steel radar mount collar beneath radome
    faces += add_oval_frustum(0.26, 0.26, 3.45, 0.22, 0.22, 3.62, 8, M_METAL)

    # 6. Faceted 12x8 cream radome sphere crown (r = 0.52m, centered at Z = 3.98m -> peak at exact Z = 4.50m!)
    res = bmesh.ops.create_uvsphere(
        bm, u_segments=12, v_segments=6, radius=0.52, matrix=Matrix.Translation((0.0, 0.0, 3.98)), calc_uvs=False
    )
    sphere_verts = set(res["verts"])
    sphere_faces = [f for f in bm.faces if all(v in sphere_verts for v in f.verts)]
    for f in sphere_faces:
        f.material_index = M_CREAM
    faces.extend(sphere_faces)

    project_box_world_uv(bm, faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    obj = _finalize_mesh("hero_bow_wheelhouse_mast", bm, mat_list, sharp_deg=18.0)

    col_verts = []
    for z, rx, ry in ((0.0, 2.55, 3.65), (1.58, 2.55, 3.65), (4.50, 0.60, 0.60)):
        for i in range(8):
            ang = i * (2.0 * math.pi / 8.0)
            col_verts.append((math.cos(ang) * rx, math.sin(ang) * ry, z))
    col = make_ucx_convex_collider("UCX_hero_bow_wheelhouse_mast_00", col_verts, parent=obj)
    return [obj], [col]


# ---------------------------------------------------------------------------
# 3. hero_aft_balcony_canopy (5.0 x 15.0 x 3.20m, matches ref02_aft_balcony_reverse_vista)
# ---------------------------------------------------------------------------
def build_hero_aft_balcony_canopy(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL], mats[MAT_TERRACOTTA], mats[MAT_TIMBER], mats[MAT_TRIM]]
    M_CREAM, M_TEAL, M_TERRA, M_TIMB, M_TRIM = 0, 1, 2, 3, 4

    bm = bmesh.new()
    faces = []

    # 1. Y-symmetric Aft cabin bulkhead wall along West edge (X: -2.50..-1.75, Y: -7.50..+7.50, Z: 0.0..2.92)
    faces += add_box_bounds(bm, -2.50, -1.75, -7.50, 7.50, 0.0, 2.66, M_CREAM)
    faces += add_box_bounds(bm, -2.52, -1.73, -7.50, 7.50, 2.662, 2.94, M_TEAL)     # dusty-teal cornice
    faces += add_box_bounds(bm, -2.54, -1.72, -7.50, 7.50, 2.942, 3.12, M_TERRA)    # terracotta roof parapet

    # 3 recessed dark-glass cabin door/window panels facing East (+X) + timber frames & warm center transom lamp (matches ref02!)
    u0_g, u1_g, v0_g, v1_g = trim_cell_inner("3B_glass", pad_px=8)
    u0_l, u1_l, v0_l, v1_l = trim_cell_inner("3B_lamp", pad_px=8)
    for yc, half_w in ((-4.6, 0.90), (0.0, 1.35), (4.6, 0.90)):
        # Frame surround
        faces += add_box_bounds(bm, -1.76, -1.68, yc - half_w - 0.12, yc + half_w + 0.12, 0.02, 2.34, M_TIMB)
        # Glass pane proud 1cm outside frame inner
        gf = add_box_bounds(bm, -1.70, -1.65, yc - half_w, yc + half_w, 0.08, 2.22, M_TRIM)
        _set_uv_rect(bm, gf, u0_g, u1_g, v0_g, v1_g, axis="yz")
    # Center transom amber lamp above middle doorway
    lf = add_box_bounds(bm, -1.75, -1.63, -0.55, 0.55, 2.40, 2.54, M_TRIM)
    _set_uv_rect(bm, lf, u0_l, u1_l, v0_l, v1_l, axis="yz")

    # 2. Heavy Weathered Timber Pergola (4 posts along X=+2.20, Z: 0..2.98, beams at Z=2.66..3.08 -> 2.66m clear headroom!)
    post_ys = (-6.85, -2.30, 2.30, 6.85)
    for py in post_ys:
        faces += add_box(bm, (2.20, py, 1.49), (0.24, 0.24, 2.98), M_TIMB)
        # Cross tie beam running West-East from bulkhead to front post (Z: 2.74..2.96)
        faces += add_box_bounds(bm, -1.80, 2.48, py - 0.10, py + 0.10, 2.74, 2.96, M_TIMB)
    # Main longitudinal front pergola header beam (X: 2.08..2.32, Y: -7.45..+7.45, Z: 2.962..3.18)
    faces += add_box_bounds(bm, 2.08, 2.32, -7.45, 7.45, 2.962, 3.18, M_TIMB)
    # Rear ledger beam against bulkhead (X: -1.78..-1.56, Y: -7.45..+7.45, Z: 2.962..3.18)
    faces += add_box_bounds(bm, -1.78, -1.56, -7.45, 7.45, 2.962, 3.18, M_TIMB)
    # 7 decorative overhead pergola rafter tails spanning X: -1.60..+2.50 at Z: 2.97..3.14
    for ry in (-6.85, -4.58, -2.30, 0.0, 2.30, 4.58, 6.85):
        faces += add_box_bounds(bm, -1.60, 2.50, ry - 0.07, ry + 0.07, 2.97, 3.14, M_TIMB)

    project_box_world_uv(bm, faces)

    # 3. Three bays of iconic red-and-cream striped canvas awnings slung gently under the rafters (matches ref02!)
    u0_a, u1_a, v0_a, v1_a = trim_cell_inner("1A_awning_red_cream", pad_px=8)
    bay_spans = ((-6.70, -2.45), (-2.15, 2.15), (2.45, 6.70))
    for y0, y1 in bay_spans:
        # Subtle pitched two-panel slung canopy (Z: 2.86 at edges dipping gently to 2.66 in center, thickness 0.035m)
        x_pts = (-1.65, 0.25, 2.12)
        z_pts = (2.90, 2.66, 2.90)
        for seg in range(2):
            xa, xb = x_pts[seg], x_pts[seg + 1]
            za, zb = z_pts[seg], z_pts[seg + 1]
            t = 0.035
            vs = [
                bm.verts.new((xa, y0, za)),
                bm.verts.new((xb, y0, zb)),
                bm.verts.new((xb, y1, zb)),
                bm.verts.new((xa, y1, za)),
                bm.verts.new((xa, y0, za - t)),
                bm.verts.new((xb, y0, zb - t)),
                bm.verts.new((xb, y1, zb - t)),
                bm.verts.new((xa, y1, za - t)),
            ]
            # Offset segment 1 by 2mm along Y to avoid coplanar shared seam at x=0.25
            if seg == 1:
                for v in vs:
                    v.co.x += 0.002
            af = [
                bm.faces.new((vs[0], vs[1], vs[2], vs[3])),
                bm.faces.new((vs[5], vs[4], vs[7], vs[6])),
                bm.faces.new((vs[4], vs[5], vs[1], vs[0])),
                bm.faces.new((vs[6], vs[7], vs[3], vs[2])),
                bm.faces.new((vs[7], vs[4], vs[0], vs[3])),
                bm.faces.new((vs[5], vs[6], vs[2], vs[1])),
            ]
            for f in af:
                f.material_index = M_TRIM
            _set_uv_rect(bm, af, u0_a, u1_a, v0_a, v1_a, axis="xy")

    obj = _finalize_mesh("hero_aft_balcony_canopy", bm, mat_list, sharp_deg=30.0)

    c0 = make_ubx_collider("UBX_hero_aft_balcony_canopy_00", (-2.12, 0.0, 1.56), (0.76, 15.0, 3.12), parent=obj)
    cols = [c0]
    for idx, py in enumerate(post_ys, start=1):
        cols.append(make_ubx_collider(f"UBX_hero_aft_balcony_canopy_{idx:02d}", (2.20, py, 1.49), (0.26, 0.26, 2.98), parent=obj))
    cols.append(make_ubx_collider("UBX_hero_aft_balcony_canopy_05", (0.35, 0.0, 2.92), (4.30, 15.0, 0.45), parent=obj))
    return [obj], cols


# ---------------------------------------------------------------------------
# 4. arch_walkway_canopy_4m (4.0 x 2.5 x 2.90m, matches map03 upper-left foreground!)
# ---------------------------------------------------------------------------
def build_arch_walkway_canopy_4m(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_TIMBER], mats[MAT_TRIM]]
    M_TIMB, M_TRIM = 0, 1

    bm = bmesh.new()
    faces = []

    # 2 sturdy timber posts on inner-west & inner-east edge (Y=0.18, Z: 0.0..2.65m)
    faces += add_box(bm, (0.14, 0.18, 1.325), (0.20, 0.20, 2.65), M_TIMB)
    faces += add_box(bm, (3.86, 0.18, 1.325), (0.20, 0.20, 2.65), M_TIMB)
    # 2 outer shorter posts resting on Level 2 outer gunwale (or full height to Z=0.0 at Y=2.06 so 0 floating!)
    faces += add_box(bm, (0.14, 2.06, 1.425), (0.18, 0.18, 2.85), M_TIMB)
    faces += add_box(bm, (3.86, 2.06, 1.425), (0.18, 0.18, 2.85), M_TIMB)

    # Top longitudinal beams (inner at Z=2.55..2.70, outer at Z=2.76..2.90) + 3 sloped cross rafters
    faces += add_box_bounds(bm, 0.0, 4.0, 0.09, 0.27, 2.55, 2.70, M_TIMB)
    faces += add_box_bounds(bm, 0.0, 4.0, 1.98, 2.14, 2.75, 2.90, M_TIMB)
    for rx in (0.14, 2.00, 3.86):
        p0 = Vector((rx, 0.12, 2.64))
        p1 = Vector((rx, 2.16, 2.84))
        vec = p1 - p0
        rot = vec.to_track_quat("Y", "Z").to_euler()
        faces += add_box(bm, (p0 + p1) * 0.5, (0.11, vec.length + 0.06, 0.11), M_TIMB, rot_euler=rot)
    project_box_world_uv(bm, faces)

    # Sloped red-and-cream striped canvas awning panel spanning X: 0..4.0, Y: 0.0..2.40, Z: 2.58..2.86 (>= 2.50m headroom!)
    u0_a, u1_a, v0_a, v1_a = trim_cell_inner("1A_awning_red_cream", pad_px=8)
    p0 = Vector((2.0, 1.20, 2.74))
    slope_rad = math.atan2(0.24, 2.35)
    awning = add_box(bm, p0, (3.98, 2.40, 0.045), M_TRIM, rot_euler=(slope_rad, 0.0, 0.0))
    _set_uv_rect(bm, awning, u0_a, u1_a, v0_a, v1_a, axis="xy")

    obj = _finalize_mesh("arch_walkway_canopy_4m", bm, mat_list, sharp_deg=32.0)
    c0 = make_ubx_collider("UBX_arch_walkway_canopy_4m_00", (0.14, 0.18, 1.40), (0.22, 0.22, 2.80), parent=obj)
    c1 = make_ubx_collider("UBX_arch_walkway_canopy_4m_01", (3.86, 0.18, 1.40), (0.22, 0.22, 2.80), parent=obj)
    return [obj], [c0, c1]


def main() -> None:
    ensure_output_dirs()
    builders = [
        ("hero_bow_bridge_cabin", build_hero_bow_bridge_cabin, 0.0),
        ("hero_bow_wheelhouse_mast", build_hero_bow_wheelhouse_mast, 0.0),
        ("hero_aft_balcony_canopy", build_hero_aft_balcony_canopy, 0.0),
        ("arch_walkway_canopy_4m", build_arch_walkway_canopy_4m, 0.0),
    ]
    reports = {}
    all_ok = True
    for asset_id, builder, ground in builders:
        clear_scene()
        mats = append_shared_materials()
        render_objs, collider_objs = builder(mats)
        out_fbx = ARCH_OUT_DIR / f"{asset_id}.fbx"
        rep = audit_and_export_unity_fbx(asset_id, render_objs, collider_objs, out_fbx, ground=ground, run_shading_audit=True)
        reports[asset_id] = rep
        ok = rep["audit_pass"] and rep["shading_pass"] and rep["round_trip_pass"]
        if not ok:
            all_ok = False
        print(
            f"[WP3] {asset_id}: tris={rep['lod0_tris']} fbx_kb={rep['fbx_bytes']//1024} "
            f"audit={rep['audit_pass']} shading={rep['shading_pass']} rt={rep['round_trip_pass']} "
            f"errs={rep['audit_errors']} sh_v={rep['shading_verdict']} rt_d={rep['round_trip_diffs']}",
            flush=True,
        )

    out_rep = REPORTS_DIR / "wp3_superstructure_report.json"
    out_rep.write_text(json.dumps({"gate": "wp3_superstructure", "all_passed": all_ok, "assets": {k: {"lod0_tris": v["lod0_tris"], "fbx_bytes": v["fbx_bytes"], "audit_pass": v["audit_pass"], "shading_pass": v["shading_pass"], "round_trip_pass": v["round_trip_pass"]} for k, v in reports.items()}}, indent=2), encoding="utf-8")
    print("WP3_RESULT=" + json.dumps({"all_passed": all_ok, "report": str(out_rep)}), flush=True)
    if not all_ok:
        sys.exit(2)


if __name__ == "__main__":
    main()
