"""WP5: Distant Coastal Cove Backdrop — Canyon Cliffs, Hillside Favelas, Aqueduct, and Coastal Trees (5 assets)."""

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
    MAT_STUCCO_CREAM,
    MAT_STUCCO_TEAL,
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
)
from lib.uv_utils import (  # noqa: E402
    build_lightmap_uvs,
    project_box_world_uv,
)

ensure_skill_paths()
import bx_hardsurface as HS  # noqa: E402

BG_OUT_DIR = MESHES_DIR / "Backdrop"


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


def _finalize_mesh(name: str, bm: bmesh.types.BMesh, materials: list[bpy.types.Material], sharp_deg: float = 20.0) -> bpy.types.Object:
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


def _add_tapered_rock_pillar(bm: bmesh.types.BMesh, cx: float, cy: float, z0: float, z1: float, rx0: float, ry0: float, rx1: float, ry1: float, segs: int, rot_z: float, mat_idx: int):
    """Build a crisp faceted tapered low-poly canyon rock massif / mesa block (strictly convex)."""
    r0, r1 = [], []
    for i in range(segs):
        ang = rot_z + (i + 0.5) * (2.0 * math.pi / segs)
        ca, sa = math.cos(ang), math.sin(ang)
        r0.append(bm.verts.new((cx + ca * rx0, cy + sa * ry0, z0)))
        r1.append(bm.verts.new((cx + ca * rx1, cy + sa * ry1, z1)))
    faces = []
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
        f.material_index = mat_idx
        faces.append(f)
    fb = bm.faces.new(list(reversed(r0)))
    ft = bm.faces.new(r1)
    fb.material_index = mat_idx
    ft.material_index = mat_idx
    faces.extend([fb, ft])
    return faces


# ---------------------------------------------------------------------------
# 1. bg_canyon_cliff_wall (120 x 60 x 75m, angular terracotta Mexican canyon mesas)
# ---------------------------------------------------------------------------
def build_bg_canyon_cliff_wall(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_TERRACOTTA], mats[MAT_STUCCO_CREAM]]
    M_TERRA, M_CREAM = 0, 1

    bm = bmesh.new()
    faces = []

    # Continuous coastal cliff base ridge (Z: -2.0..18.0) connecting all buttresses cleanly
    faces += _add_tapered_rock_pillar(bm, 0.0, 2.0, -2.0, 22.0, 60.0, 28.0, 52.0, 22.0, 8, 0.12, M_TERRA)

    # 7 dramatic staggered faceted canyon mesa towers & coastal crags peaking at Z=75m (matches map03!)
    crags = [
        # (cx, cy, z0, z1, rx0, ry0, rx1, ry1, segs, rot, mat) -- staggered z0 avoids coplanar overlap!
        (-42.0, 6.0, -1.7, 56.0, 24.0, 18.0, 14.0, 11.0, 7, 0.25, M_TERRA),
        (-20.0, 10.0, -1.5, 75.0, 26.0, 20.0, 16.0, 12.0, 7, 0.55, M_TERRA),
        (6.0, 12.0, -1.3, 68.0, 28.0, 21.0, 17.0, 13.0, 7, 0.18, M_TERRA),
        (32.0, 8.0, -1.1, 58.0, 24.0, 18.0, 13.0, 10.0, 7, 0.72, M_TERRA),
        (48.0, 2.0, -0.9, 42.0, 18.0, 15.0, 10.0, 8.0, 6, 0.35, M_TERRA),
        (-32.0, -8.0, -0.7, 30.0, 16.0, 12.0, 11.0, 8.0, 6, 0.42, M_CREAM),
        (22.0, -10.0, -0.5, 26.0, 18.0, 13.0, 12.0, 9.0, 6, 0.61, M_CREAM),
    ]
    for c in crags:
        faces += _add_tapered_rock_pillar(bm, *c)
    # Pale cream sedimentary mesa cap strata on the two tallest peaks (zero coplanar overlap)
    faces += _add_tapered_rock_pillar(bm, -20.0, 10.0, 66.0, 75.2, 17.5, 13.0, 15.2, 11.2, 7, 0.55, M_CREAM)
    faces += _add_tapered_rock_pillar(bm, 6.0, 12.0, 59.0, 68.2, 18.5, 14.0, 16.0, 12.0, 7, 0.18, M_CREAM)

    project_box_world_uv(bm, faces, tile_size_m=12.0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    obj = _finalize_mesh("bg_canyon_cliff_wall", bm, mat_list, sharp_deg=14.0)
    return [obj], []


# ---------------------------------------------------------------------------
# 2 & 3. bg_favela_cluster_a (18 houses + cove stair) & bg_favela_cluster_b (9 houses)
# ---------------------------------------------------------------------------
def _build_favela_cluster(
    name: str,
    base_size: tuple[float, float, float],
    houses: list[tuple[float, float, float, float, float, float, int, bool]],
    include_stair: bool,
    mats: dict[str, bpy.types.Material],
):
    mat_list = [mats[MAT_TERRACOTTA], mats[MAT_STUCCO_CREAM], mats[MAT_STUCCO_TEAL], mats[MAT_TRIM]]
    M_TERRA, M_CREAM, M_TEAL, M_TRIM = 0, 1, 2, 3

    bm = bmesh.new()
    faces = []
    u0_g, u1_g, v0_g, v1_g = trim_cell_inner("3B_glass", pad_px=8)
    u0_a, u1_a, v0_a, v1_a = trim_cell_inner("1A_awning_red_cream", pad_px=8)

    # Stepped rock foundation plinth connecting every house solidly to Z = 0.0
    bw, bd, bh = base_size
    faces += _add_tapered_rock_pillar(bm, 0.0, 1.5, 0.0, bh * 0.42, bw * 0.52, bd * 0.50, bw * 0.46, bd * 0.42, 6, 0.08, M_TERRA)
    faces += _add_tapered_rock_pillar(bm, 0.0, 4.5, 0.05, bh * 0.72, bw * 0.44, bd * 0.36, bw * 0.38, bd * 0.28, 6, 0.14, M_TERRA)

    for idx, (hx, hy, hz, w, d, h, m_idx, has_awning) in enumerate(houses):
        # House body extends cleanly 1.5m below hz into rock terrace (zero floating!)
        z_bot = max(0.02 + idx * 0.004, hz - 1.5)
        faces += add_box_bounds(bm, hx - w * 0.5, hx + w * 0.5, hy - d * 0.5, hy + d * 0.5, z_bot, hz + h, m_idx)
        # Roof parapet cornice cap (slightly wider & proud 0.35m)
        cap_m = M_CREAM if m_idx != M_CREAM else M_TERRA
        faces += add_box_bounds(bm, hx - w * 0.52, hx + w * 0.52, hy - d * 0.52, hy + d * 0.52, hz + h - 0.10, hz + h + 0.32, cap_m)
        # Simple dark window blocks facing South (-Y toward the yacht!)
        for wx_off in (-w * 0.24, w * 0.24):
            wf = add_box(bm, (hx + wx_off, hy - d * 0.5 - 0.04, hz + h * 0.58), (w * 0.20, 0.12, h * 0.26), M_TRIM)
            _set_uv_rect(bm, wf, u0_g, u1_g, v0_g, v1_g, axis="xz")
        if has_awning:
            af = add_box(bm, (hx, hy - d * 0.5 - 0.55, hz + h * 0.45), (w * 0.72, 1.20, 0.14), M_TRIM, rot_euler=(math.radians(-18.0), 0.0, 0.0))
            _set_uv_rect(bm, af, u0_a, u1_a, v0_a, v1_a, axis="xy")

    # Iconic stepped coastal stone cove stairway leading down toward sea (matches map03!)
    if include_stair:
        for s in range(8):
            sz = s * 1.15
            sy = -bd * 0.46 + s * 1.10
            faces += add_box_bounds(bm, -3.5, 1.5, sy - 0.75, sy + 0.75, 0.01 + s * 0.005, sz + 1.25, M_CREAM)

    project_box_world_uv(bm, faces, tile_size_m=6.0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    obj = _finalize_mesh(name, bm, mat_list, sharp_deg=26.0)
    return [obj], []


def build_bg_favela_cluster_a(mats: dict[str, bpy.types.Material]):
    # 18 stacked hillside Mexican favela houses stepping from Z=1.5m to Z=24.0m
    houses = [
        # Lower terrace (row 1)
        (-15.5, -5.5, 1.5, 5.2, 4.6, 5.4, 1, False),
        (-9.2, -6.2, 1.2, 5.6, 4.8, 5.8, 0, True),
        (5.5, -6.0, 1.4, 5.8, 4.6, 5.5, 2, True),
        (12.2, -5.2, 1.8, 5.4, 4.8, 5.2, 1, False),
        (16.8, -4.0, 2.5, 4.6, 4.4, 5.0, 0, False),
        # Mid terrace (row 2)
        (-14.0, 0.2, 6.2, 6.0, 5.2, 6.2, 0, False),
        (-7.5, -0.5, 6.5, 6.2, 5.4, 6.8, 1, True),
        (-1.2, 0.0, 6.8, 5.6, 5.0, 6.2, 2, False),
        (4.8, -0.6, 6.4, 6.4, 5.2, 6.6, 0, True),
        (11.5, 0.2, 6.6, 5.8, 5.0, 6.0, 1, False),
        (16.0, 1.4, 7.2, 4.8, 4.6, 5.6, 2, False),
        # Upper terrace (row 3)
        (-11.8, 5.8, 12.0, 6.2, 5.4, 6.8, 1, False),
        (-5.2, 6.4, 12.8, 6.8, 5.6, 7.4, 0, True),
        (1.6, 6.0, 12.4, 6.0, 5.2, 7.0, 1, False),
        (8.2, 5.6, 12.2, 6.2, 5.4, 6.6, 2, False),
        (13.8, 6.2, 11.8, 5.2, 4.8, 6.2, 0, False),
        # Summit ridge (row 4, peaks at Z ~ 24m)
        (-3.5, 10.2, 17.0, 6.4, 5.0, 6.8, 0, False),
        (4.2, 10.0, 17.2, 6.0, 5.0, 6.5, 1, False),
    ]
    return _build_favela_cluster("bg_favela_cluster_a", (40.0, 28.0, 24.0), houses, include_stair=True, mats=mats)


def build_bg_favela_cluster_b(mats: dict[str, bpy.types.Material]):
    # 9 coastal cliffside hamlet houses stepping to Z=14m
    houses = [
        (-9.0, -3.5, 1.0, 5.0, 4.4, 4.6, 1, False),
        (-3.2, -4.0, 1.2, 5.4, 4.6, 4.8, 0, True),
        (3.4, -3.6, 1.0, 5.2, 4.4, 4.6, 2, False),
        (9.2, -3.0, 1.4, 4.8, 4.2, 4.4, 1, False),
        (-6.8, 1.8, 4.8, 5.6, 4.8, 5.2, 0, False),
        (-0.4, 2.2, 5.2, 6.0, 5.0, 5.6, 1, True),
        (6.0, 1.8, 5.0, 5.4, 4.8, 5.0, 0, False),
        (-3.0, 6.0, 8.6, 5.6, 4.6, 5.2, 2, False),
        (3.2, 5.8, 8.4, 5.4, 4.6, 5.4, 1, False),
    ]
    return _build_favela_cluster("bg_favela_cluster_b", (26.0, 18.0, 14.0), houses, include_stair=False, mats=mats)


# ---------------------------------------------------------------------------
# 4. bg_aqueduct_bridge (85 x 5 x 32m, 6 tall classical arches, matches map03 right horizon!)
# ---------------------------------------------------------------------------
def build_bg_aqueduct_bridge(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_STUCCO_CREAM], mats[MAT_TERRACOTTA]]
    M_CREAM, M_TERRA = 0, 1

    bm = bmesh.new()
    faces = []

    n_arches = 6
    span = 80.0 / n_arches  # 13.33m center-to-center across 7 piers
    pier_xs = [-40.0 + i * span for i in range(n_arches + 1)]

    # 7 tall tapered cream stone piers (Z: 0.0..27.5)
    for idx, px in enumerate(pier_xs):
        # Pier base footing
        faces += add_box_bounds(bm, px - 2.1, px + 2.1, -2.50, 2.50, 0.0, 3.50, M_CREAM)
        # Main vertical pier shaft
        faces += add_box_bounds(bm, px - 1.65, px + 1.65, -2.20, 2.20, 3.502, 27.65, M_CREAM)
        # Pier impost capital band (terracotta accent)
        faces += add_box_bounds(bm, px - 1.95, px + 1.95, -2.38, 2.38, 21.80, 22.80, M_TERRA)

    # 6 faceted semicircular arch rings bridging adjacent piers (springing at Z=22.4, crown at Z=27.2)
    for i in range(n_arches):
        cx = 0.5 * (pier_xs[i] + pier_xs[i + 1])
        arch_r = (span - 3.30) * 0.5  # ~5.0m clear arch radius
        n_segs = 6
        for k in range(n_segs):
            a0 = math.pi * (k / n_segs)
            a1 = math.pi * ((k + 1) / n_segs)
            am = 0.5 * (a0 + a1)
            seg_len = 2.0 * (arch_r + 0.65) * math.sin(math.pi / (2.0 * n_segs)) + 0.45
            vx = cx - math.cos(am) * (arch_r + 0.65)
            vz = 22.4 + math.sin(am) * (arch_r + 0.65)
            rot_y = -(am - math.pi * 0.5)
            # Step alternating voussoirs by 8mm in Y -> zero coplanar overlap!
            dy = 4.20 if (k % 2 == 0) else 4.18
            faces += add_box(bm, (vx, 0.0, vz), (seg_len, dy, 1.45), M_CREAM, rot_euler=(0.0, rot_y, 0.0))

    # Continuous upper aqueduct spandrel & conduit channel deck (X: -42.5..+42.5, Z: 27.6..31.4) + terracotta cornice
    faces += add_box_bounds(bm, -42.5, 42.5, -2.25, 2.25, 27.60, 30.80, M_CREAM)
    faces += add_box_bounds(bm, -42.5, 42.5, -2.50, 2.50, 30.802, 32.00, M_TERRA)

    project_box_world_uv(bm, faces, tile_size_m=8.0)
    obj = _finalize_mesh("bg_aqueduct_bridge", bm, mat_list, sharp_deg=30.0)
    return [obj], []


# ---------------------------------------------------------------------------
# 5. bg_coastal_tree_clump (6.0 x 6.0 x 8.0m, 3 solid faceted low-poly coastal trees)
# ---------------------------------------------------------------------------
def build_bg_coastal_tree_clump(mats: dict[str, bpy.types.Material]):
    mat_list = [mats[MAT_TRIM], mats[MAT_TIMBER]]
    M_TRIM, M_TIMB = 0, 1

    bm = bmesh.new()
    u0_f, u1_f, v0_f, v1_f = trim_cell_inner("4C_agave_foliage", pad_px=8)
    trunk_faces = []
    foliage_faces = []

    # Shared low earthy root mound base so all 3 trunks connect solidly at Z=0.0 (zero floating fragments!)
    trunk_faces += _add_tapered_rock_pillar(bm, 0.0, 0.0, 0.0, 0.45, 2.1, 2.0, 1.6, 1.5, 6, 0.2, M_TIMB)

    trees = [
        # (x, y, h_trunk, crown_r, crown_h, segs)
        (-0.3, 0.2, 4.4, 2.35, 3.6, 7),
        (1.5, -0.9, 3.2, 1.85, 2.8, 6),
        (-1.6, -1.0, 2.6, 1.65, 2.4, 6),
    ]
    for tx, ty, th, cr, ch, segs in trees:
        trunk_faces += _add_tapered_rock_pillar(bm, tx, ty, 0.20, th + 0.6, 0.34, 0.34, 0.18, 0.18, 6, 0.1, M_TIMB)
        # Solid faceted icosphere-like double-frustum crown (zero alpha overdraw!)
        z_bot = th
        z_mid = th + ch * 0.45
        z_top = th + ch
        c1 = _add_tapered_rock_pillar(bm, tx, ty, z_bot, z_mid, cr * 0.55, cr * 0.55, cr, cr, segs, 0.3, M_TRIM)
        c2 = _add_tapered_rock_pillar(bm, tx, ty, z_mid - 0.04, z_top, cr * 0.96, cr * 0.96, cr * 0.18, cr * 0.18, segs, 0.3, M_TRIM)
        foliage_faces.extend(c1 + c2)

    project_box_world_uv(bm, trunk_faces, tile_size_m=4.0)
    # Map foliage from root dark sage at crown bottom to sun-lit olive at crown apex
    _set_uv_rect(bm, foliage_faces, u0_f, u1_f, v0_f, v1_f, axis="xz")

    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    obj = _finalize_mesh("bg_coastal_tree_clump", bm, mat_list, sharp_deg=14.0)
    return [obj], []


def main() -> None:
    ensure_output_dirs()
    builders = [
        ("bg_canyon_cliff_wall", build_bg_canyon_cliff_wall, None),
        ("bg_favela_cluster_a", build_bg_favela_cluster_a, 0.0),
        ("bg_favela_cluster_b", build_bg_favela_cluster_b, 0.0),
        ("bg_aqueduct_bridge", build_bg_aqueduct_bridge, 0.0),
        ("bg_coastal_tree_clump", build_bg_coastal_tree_clump, 0.0),
    ]
    reports = {}
    all_ok = True
    for asset_id, builder, ground in builders:
        clear_scene()
        mats = append_shared_materials()
        render_objs, collider_objs = builder(mats)
        out_fbx = BG_OUT_DIR / f"{asset_id}.fbx"
        rep = audit_and_export_unity_fbx(asset_id, render_objs, collider_objs, out_fbx, ground=ground, run_shading_audit=True)
        reports[asset_id] = rep
        ok = rep["audit_pass"] and rep["shading_pass"] and rep["round_trip_pass"]
        if not ok:
            all_ok = False
        print(
            f"[WP5] {asset_id}: tris={rep['lod0_tris']} fbx_kb={rep['fbx_bytes']//1024} "
            f"audit={rep['audit_pass']} shading={rep['shading_pass']} rt={rep['round_trip_pass']} "
            f"errs={rep['audit_errors']} sh_v={rep['shading_verdict']} rt_d={rep['round_trip_diffs']}",
            flush=True,
        )

    out_rep = REPORTS_DIR / "wp5_backdrop_report.json"
    out_rep.write_text(json.dumps({"gate": "wp5_backdrop", "all_passed": all_ok, "assets": {k: {"lod0_tris": v["lod0_tris"], "fbx_bytes": v["fbx_bytes"], "audit_pass": v["audit_pass"], "shading_pass": v["shading_pass"], "round_trip_pass": v["round_trip_pass"]} for k, v in reports.items()}}, indent=2), encoding="utf-8")
    print("WP5_RESULT=" + json.dumps({"all_passed": all_ok, "report": str(out_rep)}), flush=True)
    if not all_ok:
        sys.exit(2)


if __name__ == "__main__":
    main()
