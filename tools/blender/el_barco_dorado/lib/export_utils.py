"""Cycles device setup, material library linking, bx_audit/HS gating, and Unity FBX export."""

from __future__ import annotations

import json
import re
import struct
from pathlib import Path
from typing import Sequence

import bpy

from config import (
    MATERIALS_BLEND,
    REPORTS_DIR,
    ensure_skill_paths,
)

ensure_skill_paths()
import bx_audit  # noqa: E402
import bx_export as bxe  # noqa: E402
import bx_hardsurface as HS  # noqa: E402


def configure_cycles_device(scene: bpy.types.Scene, prefer_metal: bool = True) -> str:
    """Enable Apple Silicon Metal GPU when available headless, else fall back to CPU."""
    scene.render.engine = "CYCLES"
    if prefer_metal:
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "METAL"
            prefs.get_devices()
            gpu_found = False
            for dev in prefs.devices:
                if dev.type == "METAL":
                    dev.use = True
                    gpu_found = True
                else:
                    dev.use = False
            if gpu_found:
                scene.cycles.device = "GPU"
                return "METAL"
        except Exception:
            pass
    scene.cycles.device = "CPU"
    return "CPU"


def append_shared_materials(names: Sequence[str] | None = None) -> dict[str, bpy.types.Material]:
    """Append baked shared materials from `materials.blend` into the current session."""
    if not MATERIALS_BLEND.exists():
        raise FileNotFoundError(
            f"Shared material master missing: {MATERIALS_BLEND}. Run wp0_materials.py first."
        )
    with bpy.data.libraries.load(str(MATERIALS_BLEND), link=False) as (data_from, data_to):
        wanted = list(names) if names is not None else [m for m in data_from.materials if m.startswith("MAT_")]
        data_to.materials = [m for m in wanted if m in data_from.materials and m not in bpy.data.materials]

    result = {}
    for mat in bpy.data.materials:
        if mat.name.startswith("MAT_"):
            result[mat.name] = mat
    return result


def _prepare_materials_for_fbx(
    objs: Sequence[bpy.types.Object],
) -> tuple[
    list[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]],
    list[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]],
]:
    """Temporarily adapt node trees so Blender FBX exports Base Color, Normal, and Emission cleanly.

    - Bypasses AO-multiply Mix node on Base Color (Unity URP uses separate Occlusion map slot).
    - Unlinks SeparateColor/Math Metallic & Roughness chains (Unity URP reads external MetallicSmoothness PNG).
    """
    removed: list[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]] = []
    added: list[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]] = []
    seen_mats = set()

    for obj in objs:
        if obj.type != "MESH":
            continue
        for slot in obj.material_slots:
            mat = slot.material
            if not mat or mat.name in seen_mats or not mat.node_tree:
                continue
            seen_mats.add(mat.name)
            nt = mat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf:
                continue

            # 1. Direct Albedo -> Base Color (FBX ignores Mix MULTIPLY AO nodes)
            bc_sock = bsdf.inputs.get("Base Color")
            if bc_sock and bc_sock.is_linked:
                src_node = bc_sock.links[0].from_node
                if src_node.type != "TEX_IMAGE":
                    albedo_node = next(
                        (n for n in nt.nodes if n.type == "TEX_IMAGE" and n.label == "base_color"),
                        None,
                    )
                    if albedo_node is not None:
                        for lk in list(bc_sock.links):
                            removed.append((nt, lk.from_socket, bc_sock))
                            nt.links.remove(lk)
                        nt.links.new(albedo_node.outputs["Color"], bc_sock)
                        added.append((nt, albedo_node.outputs["Color"], bc_sock))

            # 2. Unlink Metallic / Roughness math chains (Unity reads external MetallicSmoothness PNG)
            for sock_name in ("Metallic", "Roughness"):
                sock = bsdf.inputs.get(sock_name)
                if sock and sock.is_linked:
                    for lk in list(sock.links):
                        removed.append((nt, lk.from_socket, sock))
                        nt.links.remove(lk)

    return removed, added


def _restore_materials_after_fbx(
    removed: Sequence[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]],
    added: Sequence[tuple[bpy.types.NodeTree, bpy.types.NodeSocket, bpy.types.NodeSocket]],
) -> None:
    for nt, src, dst in added:
        for lk in list(dst.links):
            if lk.from_socket == src:
                nt.links.remove(lk)
    for nt, src, dst in removed:
        nt.links.new(src, dst)


def scrub_fbx_local_paths(fbx_path: Path) -> int:
    """Rewrite absolute local texture paths in a binary FBX (7400/7500) to relative ../../Textures/<name>."""
    data = fbx_path.read_bytes()
    if data[:21] != b"Kaydara FBX Binary  \x00":
        return 0
    ver = struct.unpack_from("<I", data, 23)[0]
    is64 = ver >= 7500
    hdr_fmt = "<QQQB" if is64 else "<IIIB"
    hdr_sz = struct.calcsize(hdr_fmt)
    null_sz = 25 if is64 else 13
    null_bytes = b"\x00" * null_sz

    def read_node(pos: int):
        end_off, num_props, prop_len, name_len = struct.unpack_from(hdr_fmt, data, pos)
        if end_off == 0 and num_props == 0 and prop_len == 0 and name_len == 0:
            return None, pos + hdr_sz
        pos += hdr_sz
        name = data[pos : pos + name_len].decode("ascii")
        pos += name_len
        props = []
        for _ in range(num_props):
            tc = chr(data[pos])
            pos += 1
            if tc in "SR":
                length = struct.unpack_from("<I", data, pos)[0]
                pos += 4
                props.append((tc, data[pos : pos + length]))
                pos += length
            elif tc == "Y":
                props.append((tc, data[pos : pos + 2]))
                pos += 2
            elif tc == "C":
                props.append((tc, data[pos : pos + 1]))
                pos += 1
            elif tc in "IF":
                props.append((tc, data[pos : pos + 4]))
                pos += 4
            elif tc in "DL":
                props.append((tc, data[pos : pos + 8]))
                pos += 8
            elif tc in "fdilbc":
                arr_len, enc, comp_len = struct.unpack_from("<III", data, pos)
                pos += 12
                props.append((tc, (arr_len, enc, data[pos : pos + comp_len])))
                pos += comp_len
            else:
                raise ValueError(f"Unsupported FBX property type: {tc!r}")
        has_children_block = pos < end_off
        children = []
        if has_children_block:
            while pos < end_off - null_sz:
                child, pos = read_node(pos)
                if child is None:
                    break
                children.append(child)
            pos = end_off
        return (name, props, children, has_children_block), pos

    pos = 27
    nodes = []
    while True:
        node, pos = read_node(pos)
        if node is None:
            break
        nodes.append(node)
    footer_raw = data[pos:]
    fid = footer_raw[:16]
    tail_fixed = footer_raw[-140:]

    replaced = 0
    abs_tex_re = re.compile(rb"^(?:[A-Za-z]:)?[/\\].*[/\\]ElBarcoDorado[/\\]Textures[/\\]([^/\\]+)$")

    def rewrite_node(node):
        nonlocal replaced
        name, props, children, has_children_block = node
        new_props = []
        for tc, val in props:
            if tc == "S":
                match = abs_tex_re.match(val)
                if match:
                    val = b"../../Textures/" + match.group(1)
                    replaced += 1
            new_props.append((tc, val))
        new_children = [rewrite_node(ch) for ch in children]
        return (name, new_props, new_children, has_children_block)

    nodes = [rewrite_node(n) for n in nodes]
    if replaced == 0:
        return 0

    out = bytearray(data[:27])

    def emit_node(node) -> None:
        name, props, children, has_children_block = node
        start = len(out)
        out.extend(b"\x00" * hdr_sz)
        name_bytes = name.encode("ascii")
        out.extend(name_bytes)
        prop_start = len(out)
        for tc, val in props:
            out.append(ord(tc))
            if tc in "SR":
                out.extend(struct.pack("<I", len(val)))
                out.extend(val)
            elif tc in "YCIFDL":
                out.extend(val)
            elif tc in "fdilbc":
                arr_len, enc, payload = val
                out.extend(struct.pack("<III", arr_len, enc, len(payload)))
                out.extend(payload)
        prop_len = len(out) - prop_start
        if has_children_block or children:
            for child in children:
                emit_node(child)
            out.extend(null_bytes)
        struct.pack_into(hdr_fmt, out, start, len(out), len(props), prop_len, len(name_bytes))

    for node in nodes:
        emit_node(node)
    out.extend(null_bytes)
    out.extend(fid)
    out.extend(b"\x00" * 4)
    pad = (16 - (len(out) % 16)) % 16
    if pad == 0:
        pad = 16
    out.extend(b"\x00" * pad)
    out.extend(tail_fixed)
    fbx_path.write_bytes(bytes(out))
    return replaced


def audit_and_export_unity_fbx(
    asset_id: str,
    render_objs: Sequence[bpy.types.Object],
    collider_objs: Sequence[bpy.types.Object],
    out_fbx_path: Path,
    ground: float | None = 0.0,
    run_shading_audit: bool = True,
) -> dict:
    """Gate render meshes (`bx_audit` + `HS.shading_audit`), export Unity binary FBX, and verify round-trip."""
    out_fbx_path.parent.mkdir(parents=True, exist_ok=True)
    render_list = list(render_objs)
    collider_list = list(collider_objs)
    export_list = render_list + collider_list

    for obj in render_list:
        if obj.modifiers:
            HS.order_stack(obj, pin=True)

    gate = bx_audit.deliverable(render_list, profile="game", ground=ground)
    shading = {}
    shading_verdict: list[str] = []
    if run_shading_audit:
        for obj in render_list:
            sa = HS.shading_audit(obj)
            v = HS.verdict(sa)
            shading[obj.name] = {
                "eval_tris": sa.get("eval_tris"),
                "eval_non_manifold_edges": sa.get("eval_non_manifold_edges"),
                "custom_normals": sa.get("custom_normals"),
                "smear_worst_deg": (sa.get("normals") or {}).get("smear_worst_deg", 0.0),
                "clamp": sa.get("clamp", []),
                "verdict": v,
            }
            shading_verdict.extend(f"{obj.name}: {msg}" for msg in v)

    tri_count = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for obj in render_list:
        me = obj.evaluated_get(dg).to_mesh()
        tri_count += sum(len(p.vertices) - 2 for p in me.polygons)
        obj.evaluated_get(dg).to_mesh_clear()

    removed_links, added_links = _prepare_materials_for_fbx(render_list)
    try:
        exp = bxe.export(
            str(out_fbx_path),
            "unity",
            objects=export_list,
            embed_textures=False,
            path_mode="RELATIVE",
            mesh_smooth_type="FACE",
            use_tspace=True,
        )
        scrub_fbx_local_paths(out_fbx_path)
        rt = bxe.round_trip(str(out_fbx_path), objects=export_list, preset="unity")
    finally:
        _restore_materials_after_fbx(removed_links, added_links)

    report = {
        "asset_id": asset_id,
        "fbx_path": str(out_fbx_path),
        "fbx_bytes": out_fbx_path.stat().st_size if out_fbx_path.exists() else 0,
        "lod0_tris": tri_count,
        "collider_count": len(collider_list),
        "audit_pass": bool(gate["pass"]),
        "audit_errors": gate["errors"],
        "audit_warnings": gate["warnings"],
        "shading_pass": len(shading_verdict) == 0,
        "shading_verdict": shading_verdict,
        "shading_audit": shading,
        "round_trip_pass": bool(rt["pass"]),
        "round_trip_diffs": rt["diffs"],
        "export_settings": exp.get("settings", {}),
    }

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / f"{asset_id}.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
