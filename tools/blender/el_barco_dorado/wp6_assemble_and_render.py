"""WP6: Scene Assembler, Gate 2/3 Verification Renderer, and Scene Budget Reporter."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from config import (  # noqa: E402
    GATE2_CAMERAS,
    GATE3_CAMERAS,
    MASTERS_DIR,
    MESHES_DIR,
    PALETTE,
    PLACEMENT_JSON,
    RENDERS_DIR,
    REPORTS_DIR,
    TEXTURES_DIR,
    ensure_output_dirs,
    hex_to_linear,
)
from lib.export_utils import (  # noqa: E402
    append_shared_materials,
    configure_cycles_device,
)
from lib.lighting_rig import (  # noqa: E402
    add_engine_room_lamps,
    create_camera,
    setup_golden_hour_rig,
)
from lib.mesh_utils import add_box, clear_scene  # noqa: E402
from verify_metrics import verify_scene  # noqa: E402


ASSET_SUBDIR = {
    "prop_": "Props",
    "arch_": "Architecture",
    "hero_": "Architecture",
    "sub_": "EngineRoom",
    "bg_": "Backdrop",
}


def _fbx_path_for(asset_id: str) -> Path:
    for prefix, sub in ASSET_SUBDIR.items():
        if asset_id.startswith(prefix):
            return MESHES_DIR / sub / f"{asset_id}.fbx"
    raise ValueError(f"Unknown asset prefix for {asset_id}")


def _get_or_create_water_mat() -> bpy.types.Material:
    name = "MAT_Water_Coastal"
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not getattr(mat, "node_tree", None):
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = hex_to_linear(PALETTE["water_coastal"])
    bsdf.inputs["Roughness"].default_value = 0.14
    bsdf.inputs["IOR"].default_value = 1.333
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 180.0
    noise.inputs["Detail"].default_value = 3.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.05
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _import_asset_render_meshes(asset_id: str, fbx_path: Path, shared_mats: dict[str, bpy.types.Material], water_mat: bpy.types.Material) -> list[bpy.types.Mesh]:
    """Import an exported Unity FBX once and return its render Mesh datablocks wired to full PBR materials."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(fbx_path))
    imported = [o for o in bpy.data.objects if o not in before]
    meshes: list[bpy.types.Mesh] = []
    for obj in imported:
        if obj.type == "MESH" and not obj.name.startswith(("UBX_", "UCX_")):
            me = obj.data.copy()
            bpy.context.view_layer.update()
            me.transform(obj.matrix_world)
            # Re-link full baked PBR materials from materials.blend (restoring AO, MetallicSmoothness, Emission)
            for idx, mat in enumerate(me.materials):
                if mat is None:
                    continue
                base_name = mat.name.split(".")[0]
                if base_name in shared_mats:
                    me.materials[idx] = shared_mats[base_name]
                elif base_name == "MAT_Water_Coastal":
                    me.materials[idx] = water_mat
            meshes.append(me)
        bpy.data.objects.remove(obj, do_unlink=True)
    return meshes


def _make_scale_capsule(name: str, loc: tuple[float, float, float]) -> bpy.types.Object:
    """Create a 1.80m tall x 0.70m wide player capsule reference for traversal verification."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.35, radius2=0.35, depth=1.80)
    bmesh.ops.translate(bm, verts=list(bm.verts), vec=(0.0, 0.0, 0.90))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mat = bpy.data.materials.get("_ScaleCapsule") or bpy.data.materials.new("_ScaleCapsule")
    if not getattr(mat, "node_tree", None):
        mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = hex_to_linear("#E84A3C")
    bsdf.inputs["Roughness"].default_value = 0.55
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    bpy.context.scene.collection.objects.link(obj)
    return obj



def _setup_firewatch_depth_haze(scene: bpy.types.Scene) -> None:
    """Apply subtle Firewatch warm golden atmospheric mist haze (65m..340m, #E8B87E) via Blender 5.x compositor."""
    scene.use_nodes = True
    ng = getattr(scene, "compositing_node_group", None)
    if ng is None:
        ng = bpy.data.node_groups.new("Barco_DepthHaze", "CompositorNodeTree")
        scene.compositing_node_group = ng
    ng.nodes.clear()
    # Blender 5.x compositor group output interface
    if not any(s.in_out == "OUTPUT" for s in ng.interface.items_tree):
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    rl = ng.nodes.new("CompositorNodeRLayers")
    rl.location = (-500, 0)
    mix = ng.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MIX"
    mix.clamp_factor = True
    mix.location = (0, 0)
    # Mist factor scaled to 0.52 max so distant backdrop mesas/aqueduct stay crisp and atmospheric
    mult = ng.nodes.new("ShaderNodeMath")
    mult.operation = "MULTIPLY"
    mult.inputs[1].default_value = 0.52
    mult.location = (-240, 160)
    go = ng.nodes.new("NodeGroupOutput")
    go.location = (280, 0)

    mix.inputs[7].default_value = hex_to_linear(PALETTE["haze_tint"])
    ng.links.new(rl.outputs["Mist"], mult.inputs[0])
    ng.links.new(mult.outputs[0], mix.inputs[0])
    ng.links.new(rl.outputs["Image"], mix.inputs[6])
    ng.links.new(mix.outputs[2], go.inputs[0])


def assemble_scene(gate: int) -> dict:
    """Assemble placement.json instances for Gate 2 (WP1+WP2) or Gate 3 (all 159 instances)."""
    clear_scene()
    shared_mats = append_shared_materials()
    water_mat = _get_or_create_water_mat()
    placement = json.loads(PLACEMENT_JSON.read_text(encoding="utf-8"))

    allowed_prefixes = ("prop_", "arch_") if gate == 2 else ("prop_", "arch_", "hero_", "sub_", "bg_")
    instances = [
        inst for inst in placement["instances"]
        if inst["asset_id"].startswith(allowed_prefixes)
        and (gate >= 3 or inst["asset_id"] != "arch_walkway_canopy_4m")
    ]

    mesh_cache: dict[str, list[bpy.types.Mesh]] = {}
    missing_fbx: list[str] = []
    total_lod0_tris = 0
    placed_count = 0

    for idx, inst in enumerate(instances):
        aid = inst["asset_id"]
        if aid not in mesh_cache:
            fbx = _fbx_path_for(aid)
            if not fbx.exists():
                missing_fbx.append(aid)
                mesh_cache[aid] = []
                continue
            mesh_cache[aid] = _import_asset_render_meshes(aid, fbx, shared_mats, water_mat)

        meshes = mesh_cache[aid]
        if not meshes:
            continue
        sx, sy, sz = inst.get("scale", [1.0, 1.0, 1.0])
        for m_i, me in enumerate(meshes):
            obj = bpy.data.objects.new(f"{aid}_{idx:03d}_{m_i}", me)
            obj.location = (inst["x"], inst["y"], inst["z"])
            obj.rotation_euler = (0.0, 0.0, math.radians(inst.get("rot_z_deg", 0.0)))
            obj.scale = (sx, sy, sz)
            obj["asset_id"] = aid
            obj["zone"] = inst.get("zone", "")
            bpy.context.scene.collection.objects.link(obj)
            total_lod0_tris += sum(len(p.vertices) - 2 for p in me.polygons)
        placed_count += 1

    bpy.context.view_layer.update()
    return {
        "gate": gate,
        "placed_instances": placed_count,
        "unique_assets": len([k for k, v in mesh_cache.items() if v]),
        "missing_fbx": sorted(set(missing_fbx)),
        "total_lod0_tris": total_lod0_tris,
    }


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--gate", type=int, choices=(2, 3), default=2)
    parser.add_argument("--samples", type=int, default=48)
    args = parser.parse_args(argv)

    ensure_output_dirs()
    asm = assemble_scene(args.gate)
    print(f"[WP6] Assembled gate={args.gate}: {asm}", flush=True)

    scene = bpy.context.scene
    device = configure_cycles_device(scene, prefer_metal=True)
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "PNG"

    setup_golden_hour_rig(scene, include_haze=(args.gate >= 3))
    if args.gate >= 3:
        add_engine_room_lamps(scene)
        try:
            _setup_firewatch_depth_haze(scene)
        except Exception as exc:
            print(f"[WP6] Warning: mist depth haze skipped ({exc})", flush=True)

    # Run automated verify_metrics checks BEFORE adding temporary scale capsules!
    metrics = verify_scene(scene, gate=args.gate)
    print(f"[WP6] verify_metrics pass={metrics['all_passed']}: {json.dumps(metrics['checks'])}", flush=True)

    # Save master assembled .blend
    MASTERS_DIR.mkdir(parents=True, exist_ok=True)
    blend_out = MASTERS_DIR / f"el_barco_dorado_gate{args.gate}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_out))

    # Render Gate cameras
    cams = GATE2_CAMERAS if args.gate == 2 else GATE3_CAMERAS
    capsules: list[bpy.types.Object] = []

    for cam_name, pos, target, fov, ortho, (rx, ry) in cams:
        # Place 1.8m scale capsules on stairs, hatch, and cover specifically for Gate 2 cam05_traversal
        if cam_name == "gate_02_cam05_traversal":
            capsules = [
                _make_scale_capsule("Cap_Stair", (11.8, -6.2, 1.50)),
                _make_scale_capsule("Cap_Hatch", (-1.5, -3.75, -1.10)),
                _make_scale_capsule("Cap_Cover", (4.5, -3.5, 0.0)),
            ]
        elif capsules:
            for c in capsules:
                bpy.data.objects.remove(c, do_unlink=True)
            capsules = []

        # Hide main deck & upper deck for Gate 3 below-deck cutaway
        hidden_for_cutaway = []
        if cam_name == "gate_03_cam06_below_cutaway":
            for o in scene.objects:
                if o.type == "MESH" and not str(o.get("asset_id", "")).startswith("sub_"):
                    o.hide_render = True
                    hidden_for_cutaway.append(o)

        cam = create_camera(scene, cam_name, pos=pos, target=target, fov_deg=fov, ortho_scale=ortho)
        scene.camera = cam
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        out_png = RENDERS_DIR / f"{cam_name}.png"
        scene.render.filepath = str(out_png)
        print(f"[WP6] Rendering {cam_name} ({rx}x{ry}, {device})...", flush=True)
        bpy.ops.render.render(write_still=True)

        bpy.data.objects.remove(cam, do_unlink=True)
        for o in hidden_for_cutaway:
            o.hide_render = False

    for c in capsules:
        bpy.data.objects.remove(c, do_unlink=True)

    # Budget report (written on both Gate 2 and Gate 3; final scene_budget_report.json in renders/)
    fbx_files = sorted(MESHES_DIR.rglob("*.fbx"))
    png_files = sorted(TEXTURES_DIR.glob("*.png"))
    fbx_bytes = sum(p.stat().st_size for p in fbx_files)
    png_bytes = sum(p.stat().st_size for p in png_files)
    unique_mats = sorted({m.name.split(".")[0] for o in scene.objects if o.type == "MESH" for m in o.data.materials if m})

    asset_reports = {}
    assets_passing = 0
    for fbx in fbx_files:
        aid = fbx.stem
        rp = REPORTS_DIR / f"{aid}.json"
        if rp.exists():
            rep_data = json.loads(rp.read_text(encoding="utf-8"))
            ok = bool(rep_data.get("audit_pass") and rep_data.get("shading_pass") and rep_data.get("round_trip_pass"))
            if ok:
                assets_passing += 1
            asset_reports[aid] = {
                "pass": ok,
                "lod0_tris": rep_data.get("lod0_tris", 0),
                "fbx_bytes": rep_data.get("fbx_bytes", 0),
            }

    combined_mib = round((fbx_bytes + png_bytes) / (1024 * 1024), 2)
    gate3_thresholds_pass = (
        assets_passing == 37
        and asm["total_lod0_tris"] <= 85000
        and len(unique_mats) <= 9
        and combined_mib <= 40.0
        and metrics["all_passed"]
        and not asm["missing_fbx"]
    )
    budget = {
        "gate": args.gate,
        "device": device,
        "gate3_all_pass": gate3_thresholds_pass if args.gate == 3 else None,
        "assets_passing": assets_passing,
        "assets_total": len(fbx_files),
        "assembly": asm,
        "verify_metrics_pass": metrics["all_passed"],
        "verify_metrics": metrics["checks"],
        "unique_material_count": len(unique_mats),
        "unique_materials": unique_mats,
        "fbx_count": len(fbx_files),
        "png_count": len(png_files),
        "fbx_mib": round(fbx_bytes / (1024 * 1024), 2),
        "png_mib": round(png_bytes / (1024 * 1024), 2),
        "combined_mib": combined_mib,
        "asset_reports": asset_reports,
    }
    budget_path = RENDERS_DIR / ("scene_budget_report.json" if args.gate == 3 else "gate_02_budget_report.json")
    budget_path.write_text(json.dumps(budget, indent=2), encoding="utf-8")
    print("WP6_RESULT=" + json.dumps({"gate": args.gate, "verify_metrics_pass": metrics["all_passed"], "total_lod0_tris": asm["total_lod0_tris"], "budget_path": str(budget_path)}), flush=True)


if __name__ == "__main__":
    main()
