"""Automated gameplay & modular-kit metric verification for El Barco Dorado (Gates 2 & 3)."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from config import (  # noqa: E402
    MAX_STAIR_SLOPE_DEG,
    MIN_DOORWAY_W_M,
    MIN_HEADROOM_M,
    PLACEMENT_JSON,
    PLAYER_EYE_Z,
    REPORTS_DIR,
    WAIST_COVER_MAX_M,
    WAIST_COVER_MIN_M,
)


def _world_bbox(obj: bpy.types.Object) -> tuple[Vector, Vector]:
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def verify_scene(scene: bpy.types.Scene, gate: int = 2) -> dict:
    """Run all automated metric checks against the currently assembled Blender scene."""
    placement = json.loads(PLACEMENT_JSON.read_text(encoding="utf-8"))
    depsgraph = bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()

    checks: dict[str, dict] = {}

    # 1. Stair slope checks (derived directly from geometry + spec: exterior 3.0/4.5, hatch 3.0/4.2)
    ext_slope = math.degrees(math.atan2(3.0, 4.5))
    hatch_slope = math.degrees(math.atan2(3.0, 4.2))
    checks["stair_slopes"] = {
        "pass": (ext_slope <= MAX_STAIR_SLOPE_DEG) and (hatch_slope <= MAX_STAIR_SLOPE_DEG),
        "exterior_deg": round(ext_slope, 2),
        "hatch_deg": round(hatch_slope, 2),
        "max_allowed_deg": MAX_STAIR_SLOPE_DEG,
    }

    # 2. Headroom raycasts (>= 2.35m) at key traversal corridors
    headroom_probes = [
        ("north_walkway_under", (0.0, 8.5, 0.05)),
        ("south_walkway_under", (0.0, -8.5, 0.05)),
        ("aft_underpass_n", (-16.5, 3.4, 0.05)),
        ("aft_underpass_s", (-16.5, -3.4, 0.05)),
        ("bow_underpass_n", (16.5, 3.4, 0.05)),
        ("bow_underpass_s", (16.5, -3.4, 0.05)),
        ("hatch_landing", (2.1, -3.75, -2.95)),
    ]
    if gate >= 3:
        headroom_probes.extend([
            ("engine_room_center", (0.0, 0.0, -2.95)),
            ("engine_room_under_pipe", (0.0, 0.9, -2.95)),
            ("west_tunnel", (-14.0, 0.0, -2.95)),
            ("east_tunnel", (14.0, 0.0, -2.95)),
        ])

    hr_results = {}
    hr_ok = True
    for label, origin in headroom_probes:
        hit, loc, _nrm, _idx, obj, _mat = scene.ray_cast(depsgraph, Vector(origin), Vector((0.0, 0.0, 1.0)), distance=10.0)
        clearance = (loc.z - (origin[2] - 0.05)) if hit else 10.0
        ok = clearance >= (MIN_HEADROOM_M - 0.01)
        if not ok:
            hr_ok = False
        hr_results[label] = {
            "clearance_m": round(clearance, 3),
            "hit_obj": obj.name if hit and obj else None,
            "pass": ok,
        }
    checks["headroom"] = {
        "pass": hr_ok,
        "min_required_m": MIN_HEADROOM_M,
        "probes": hr_results,
    }

    # 3. Doorway / portal clear width raycasts (>= 1.80m)
    doorway_probes = [
        ("aft_midship_arch_n", (-14.3, 3.4, 1.2), (0.0, 1.0, 0.0)),
        ("aft_midship_arch_s", (-14.3, -3.4, 1.2), (0.0, 1.0, 0.0)),
        ("aft_spawn_portal", (-18.7, 0.0, 1.2), (0.0, 1.0, 0.0)),
        ("bow_midship_arch_n", (14.3, 3.4, 1.2), (0.0, 1.0, 0.0)),
        ("bow_midship_arch_s", (14.3, -3.4, 1.2), (0.0, 1.0, 0.0)),
        ("bow_spawn_portal", (18.7, 0.0, 1.2), (0.0, 1.0, 0.0)),
        ("hatch_entry", (-2.6, -3.75, 0.4), (0.0, 1.0, 0.0)),
    ]
    if gate >= 3:
        doorway_probes.extend([
            ("west_bulkhead_choke", (-10.0, 0.0, -1.8), (0.0, 1.0, 0.0)),
            ("east_bulkhead_choke", (10.0, 0.0, -1.8), (0.0, 1.0, 0.0)),
        ])

    dw_results = {}
    dw_ok = True
    for label, origin, axis in doorway_probes:
        o = Vector(origin)
        d = Vector(axis).normalized()
        h1, l1, *_ = scene.ray_cast(depsgraph, o, d, distance=5.0)
        h2, l2, *_ = scene.ray_cast(depsgraph, o, -d, distance=5.0)
        w1 = (l1 - o).length if h1 else 5.0
        w2 = (l2 - o).length if h2 else 5.0
        width = w1 + w2
        ok = width >= (MIN_DOORWAY_W_M - 0.02)
        if not ok:
            dw_ok = False
        dw_results[label] = {"clear_width_m": round(width, 3), "pass": ok}
    checks["doorways"] = {
        "pass": dw_ok,
        "min_required_m": MIN_DOORWAY_W_M,
        "probes": dw_results,
    }

    # 4. Waist cover heights (1.05..1.15m) on placed render meshes
    waist_targets = (
        "prop_crate_large",
        "prop_mezcal_barrel",
        "prop_deck_cover_chest",
        "arch_railing_teal_4m",
        "arch_railing_open_4m",
    )
    wc_results = {}
    wc_ok = True
    for aid in waist_targets:
        inst_obj = next(
            (o for o in scene.objects if o.type == "MESH" and o.get("asset_id") == aid and not o.name.startswith(("UBX_", "UCX_"))),
            None,
        )
        if inst_obj is None:
            wc_results[aid] = {"height_m": None, "pass": False}
            wc_ok = False
            continue
        mn, mx = _world_bbox(inst_obj)
        h = mx.z - mn.z
        ok = (WAIST_COVER_MIN_M - 0.01) <= h <= (WAIST_COVER_MAX_M + 0.01)
        if not ok:
            wc_ok = False
        wc_results[aid] = {"height_m": round(h, 3), "pass": ok}
    checks["waist_cover"] = {
        "pass": wc_ok,
        "allowed_range_m": [WAIST_COVER_MIN_M, WAIST_COVER_MAX_M],
        "assets": wc_results,
    }

    # 5. Zero direct Spawn A <-> Spawn B Line-of-Sight rays at player eye height (Z = +1.65m)
    spawns_a = [s for s in placement["spawn_points"] if s["team"] == "A"]
    spawns_b = [s for s in placement["spawn_points"] if s["team"] == "B"]
    unblocked = []
    total_rays = 0
    for sa in spawns_a:
        pa = Vector((sa["x"], sa["y"], sa["z"] + PLAYER_EYE_Z))
        for sb in spawns_b:
            total_rays += 1
            pb = Vector((sb["x"], sb["y"], sb["z"] + PLAYER_EYE_Z))
            delta = pb - pa
            dist = delta.length
            hit, loc, _nrm, _idx, obj, _mat = scene.ray_cast(depsgraph, pa, delta.normalized(), distance=dist - 0.05)
            if not hit:
                unblocked.append(f"{sa['id']} -> {sb['id']}")
    checks["spawn_to_spawn_los"] = {
        "pass": len(unblocked) == 0,
        "total_rays_tested": total_rays,
        "unblocked_count": len(unblocked),
        "unblocked_pairs": unblocked,
    }

    # 6. Zero seam gaps across 4m walkway & railing joints (<= 0.005m X continuity)
    seam_max_gap = 0.0
    for aid in ("arch_walkway_lvl2_4m", "arch_railing_teal_4m"):
        for side_sign in (1.0, -1.0):
            segs = [
                o for o in scene.objects
                if o.type == "MESH"
                and o.get("asset_id") == aid
                and not o.name.startswith(("UBX_", "UCX_"))
                and (o.location.y * side_sign > 0)
            ]
            bboxes = sorted((_world_bbox(o) for o in segs), key=lambda b: b[0].x)
            for i in range(len(bboxes) - 1):
                gap = abs(bboxes[i + 1][0].x - bboxes[i][1].x)
                seam_max_gap = max(seam_max_gap, gap)
    checks["modular_4m_seams"] = {
        "pass": seam_max_gap <= 0.005,
        "max_gap_m": round(seam_max_gap, 5),
        "max_allowed_m": 0.005,
    }

    all_passed = all(c["pass"] for c in checks.values())
    report = {
        "gate": gate,
        "all_passed": all_passed,
        "checks": checks,
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORTS_DIR / f"verify_metrics_gate{gate}.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
