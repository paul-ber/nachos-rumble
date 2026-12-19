"""Grid-aligned bmesh builders, bevel/custom-normal stacks, and UBX/UCX collider helpers."""

from __future__ import annotations

import math
from typing import Iterable, Sequence

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from config import UV_LIGHT_NAME, UV_TEX_NAME


def clear_scene() -> None:
    """Reset the active Blender file to a clean empty scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def ensure_uv_layers(mesh: bpy.types.Mesh) -> tuple[bpy.types.MeshUVLoopLayer, bpy.types.MeshUVLoopLayer]:
    """Ensure UVMap (channel 0) and UVMap_Light (channel 1) exist in exact order."""
    if UV_TEX_NAME not in mesh.uv_layers:
        mesh.uv_layers.new(name=UV_TEX_NAME)
    if UV_LIGHT_NAME not in mesh.uv_layers:
        mesh.uv_layers.new(name=UV_LIGHT_NAME)
    uv_tex = mesh.uv_layers[UV_TEX_NAME]
    uv_light = mesh.uv_layers[UV_LIGHT_NAME]
    mesh.uv_layers.active = uv_tex
    uv_tex.active_render = True
    return uv_tex, uv_light


def new_mesh_object(name: str, bm: bmesh.types.BMesh, materials: Sequence[bpy.types.Material] = ()) -> bpy.types.Object:
    """Finalize a BMesh into a scene-linked Object with clean normals and UV layers."""
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ensure_uv_layers(mesh)
    for mat in materials:
        mesh.materials.append(mat)
    mesh.shade_smooth()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_box(
    bm: bmesh.types.BMesh,
    center: Sequence[float],
    size: Sequence[float],
    mat_index: int = 0,
    rot_euler: Sequence[float] = (0.0, 0.0, 0.0),
) -> list[bmesh.types.BMFace]:
    """Add an oriented box centered at `center` with dimensions `size` (wx, dy, hz)."""
    sx, sy, sz = size
    mat = (
        Matrix.Translation(Vector(center))
        @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
        @ Matrix.Diagonal((sx, sy, sz, 1.0))
    )
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat, calc_uvs=False)
    verts = set(res["verts"])
    faces = [f for f in bm.faces if all(v in verts for v in f.verts)]
    for face in faces:
        face.material_index = mat_index
    return faces


def add_box_bounds(
    bm: bmesh.types.BMesh,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    mat_index: int = 0,
) -> list[bmesh.types.BMFace]:
    """Add an axis-aligned box spanning [x0..x1, y0..y1, z0..z1]."""
    center = ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5)
    size = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    return add_box(bm, center, size, mat_index=mat_index)


def add_cylinder(
    bm: bmesh.types.BMesh,
    center: Sequence[float],
    radius_bottom: float,
    radius_top: float,
    height: float,
    segments: int = 12,
    mat_index: int = 0,
    rot_euler: Sequence[float] = (0.0, 0.0, 0.0),
    cap_ends: bool = True,
) -> list[bmesh.types.BMFace]:
    """Add a closed or open cone/cylinder centered at `center`."""
    mat = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=cap_ends,
        cap_tris=False,
        segments=segments,
        radius1=radius_bottom,
        radius2=radius_top,
        depth=height,
        matrix=mat,
        calc_uvs=False,
    )
    verts = set(res["verts"])
    faces = [f for f in bm.faces if all(v in verts for v in f.verts)]
    for face in faces:
        face.material_index = mat_index
    return faces


def apply_bevel_and_weighted_normals(
    obj: bpy.types.Object,
    bevel_width: float = 0.012,
    angle_deg: float = 32.0,
    segments: int = 1,
) -> None:
    """Apply hard-surface bevel + Weighted Normal + custom-normal-safe triangulation."""
    bpy.context.view_layer.update()
    if obj.scale != Vector((1.0, 1.0, 1.0)):
        obj.data.transform(Matrix.Diagonal(obj.scale).to_4x4())
        obj.scale = (1.0, 1.0, 1.0)
    obj.data.shade_smooth()

    if bevel_width > 0.0:
        bev = obj.modifiers.new("BX_MicroBevel", "BEVEL")
        bev.width = bevel_width
        bev.segments = segments
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(angle_deg)
        bev.use_clamp_overlap = True
        bev.harden_normals = True
        bev.miter_outer = "MITER_ARC"

    wn = obj.modifiers.new("BX_WeightedNormal", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    wn.weight = 50

    tri = obj.modifiers.new("BX_Triangulate", "TRIANGULATE")
    tri.quad_method = "BEAUTY"
    tri.keep_custom_normals = True


def collapse_modifiers(obj: bpy.types.Object) -> None:
    """Evaluate and bake all modifiers on `obj` into its mesh data while preserving custom normals."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(depsgraph)
    new_mesh = bpy.data.meshes.new_from_object(
        eval_obj,
        preserve_all_data_layers=True,
        depsgraph=depsgraph,
    )
    old_mesh = obj.data
    obj.modifiers.clear()
    obj.data = new_mesh
    new_mesh.name = old_mesh.name
    if old_mesh.users == 0:
        bpy.data.meshes.remove(old_mesh)
    ensure_uv_layers(obj.data)


def make_ubx_collider(
    name: str,
    center: Sequence[float],
    size: Sequence[float],
    parent: bpy.types.Object | None = None,
    rot_euler: Sequence[float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    """Create an 8-vertex axis-aligned box collider mesh (`UBX_*`)."""
    bm = bmesh.new()
    add_box(bm, center, size, rot_euler=rot_euler)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.display_type = "WIRE"
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def make_ucx_convex_collider(
    name: str,
    verts: Iterable[Sequence[float]],
    parent: bpy.types.Object | None = None,
) -> bpy.types.Object:
    """Create a convex hull collider mesh (`UCX_*`) from explicit vertices (<= 64 verts)."""
    bm = bmesh.new()
    for pt in verts:
        bm.verts.new(Vector(pt))
    bm.verts.ensure_lookup_table()
    bmesh.ops.convex_hull(bm, input=list(bm.verts))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.display_type = "WIRE"
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def make_ramp_collider(
    name: str,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z_start: float,
    z_end: float,
    parent: bpy.types.Object | None = None,
) -> bpy.types.Object:
    """Create a 6-vertex smooth stair wedge collider (`UCX_*_RAMP`)."""
    verts = [
        (x0, y0, z_start),
        (x0, y1, z_start),
        (x1, y0, z_start),
        (x1, y1, z_start),
        (x1, y0, z_end),
        (x1, y1, z_end),
    ]
    return make_ucx_convex_collider(name, verts, parent=parent)
