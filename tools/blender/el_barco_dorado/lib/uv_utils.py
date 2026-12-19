"""Consistent 256/512 px/m UV projection, trim-atlas cell mapping, and lightmap packing."""

from __future__ import annotations

import math
from typing import Iterable

import bmesh
import bpy
from mathutils import Vector

from config import TILE_WORLD_SIZE_M, UV_LIGHT_NAME, UV_TEX_NAME, trim_cell_inner


def project_box_world_uv(
    bm: bmesh.types.BMesh,
    faces: Iterable[bmesh.types.BMFace] | None = None,
    tile_size_m: float = TILE_WORLD_SIZE_M,
    uv_name: str = UV_TEX_NAME,
    u_offset: float = 0.0,
    v_offset: float = 0.0,
) -> None:
    """Axis-aligned box projection at fixed texel density (default 4.0m = 256 px/m at 1024px)."""
    uv_layer = bm.loops.layers.uv.get(uv_name) or bm.loops.layers.uv.new(uv_name)
    inv = 1.0 / tile_size_m
    target_faces = list(bm.faces) if faces is None else list(faces)
    for face in target_faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                # Top/bottom decks: plank grain runs along +X (+U)
                u, v = co.x * inv, co.y * inv
            elif ay >= ax:
                # North/south walls: horizontal bands along +X (+U), height along +Z (+V)
                u, v = co.x * inv, co.z * inv
            else:
                # East/west walls: horizontal bands along +Y (+U), height along +Z (+V)
                u, v = co.y * inv, co.z * inv
            loop[uv_layer].uv = (u + u_offset, v + v_offset)


def map_faces_to_trim_cell(
    bm: bmesh.types.BMesh,
    faces: Iterable[bmesh.types.BMFace],
    cell_key: str,
    uv_name: str = UV_TEX_NAME,
    rotate_90: bool = False,
    pad_px: int = 8,
    fit_world_axis: str = "auto",
) -> None:
    """Project `faces` cleanly into the safe inner UV rect of `TRIM_CELLS[cell_key]`."""
    uv_layer = bm.loops.layers.uv.get(uv_name) or bm.loops.layers.uv.new(uv_name)
    u0, u1, v0, v1 = trim_cell_inner(cell_key, pad_px=pad_px)
    du, dv = u1 - u0, v1 - v0
    face_list = list(faces)
    if not face_list:
        return

    for face in face_list:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        pts = []
        for loop in face.loops:
            co = loop.vert.co
            if fit_world_axis == "xy" or (fit_world_axis == "auto" and az >= ax and az >= ay):
                p = (co.x, co.y)
            elif fit_world_axis == "xz" or (fit_world_axis == "auto" and ay >= ax):
                p = (co.x, co.z)
            else:
                p = (co.y, co.z)
            if rotate_90:
                p = (p[1], p[0])
            pts.append(p)
        min_a = min(p[0] for p in pts)
        max_a = max(p[0] for p in pts)
        min_b = min(p[1] for p in pts)
        max_b = max(p[1] for p in pts)
        span_a = max(max_a - min_a, 1e-6)
        span_b = max(max_b - min_b, 1e-6)
        for loop, (pa, pb) in zip(face.loops, pts):
            lu = (pa - min_a) / span_a
            lv = (pb - min_b) / span_b
            loop[uv_layer].uv = (u0 + lu * du, v0 + lv * dv)


def map_group_to_trim_cell(
    bm: bmesh.types.BMesh,
    faces: Iterable[bmesh.types.BMFace],
    cell_key: str,
    axis_u: Vector,
    axis_v: Vector,
    uv_name: str = UV_TEX_NAME,
    pad_px: int = 8,
) -> None:
    """Project a contiguous group of faces onto a trim cell using shared U/V axes."""
    uv_layer = bm.loops.layers.uv.get(uv_name) or bm.loops.layers.uv.new(uv_name)
    u0, u1, v0, v1 = trim_cell_inner(cell_key, pad_px=pad_px)
    du, dv = u1 - u0, v1 - v0
    face_list = list(faces)
    if not face_list:
        return

    au = axis_u.normalized()
    av = axis_v.normalized()
    coords = []
    for face in face_list:
        for loop in face.loops:
            co = loop.vert.co
            coords.append((co.dot(au), co.dot(av)))
    min_a = min(c[0] for c in coords)
    max_a = max(c[0] for c in coords)
    min_b = min(c[1] for c in coords)
    max_b = max(c[1] for c in coords)
    span_a = max(max_a - min_a, 1e-6)
    span_b = max(max_b - min_b, 1e-6)
    for face in face_list:
        for loop in face.loops:
            co = loop.vert.co
            lu = (co.dot(au) - min_a) / span_a
            lv = (co.dot(av) - min_b) / span_b
            loop[uv_layer].uv = (u0 + lu * du, v0 + lv * dv)


def build_lightmap_uvs(obj: bpy.types.Object, margin: float = 0.02) -> None:
    """Generate non-overlapping UVMap_Light (channel 1) via headless Smart UV Project."""
    mesh = obj.data
    if UV_TEX_NAME not in mesh.uv_layers:
        mesh.uv_layers.new(name=UV_TEX_NAME)
    if UV_LIGHT_NAME not in mesh.uv_layers:
        mesh.uv_layers.new(name=UV_LIGHT_NAME)

    uv_tex = mesh.uv_layers[UV_TEX_NAME]
    uv_light = mesh.uv_layers[UV_LIGHT_NAME]
    mesh.uv_layers.active = uv_light

    view = bpy.context.view_layer
    for other in view.objects:
        other.select_set(False)
    obj.select_set(True)
    view.objects.active = obj

    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(66.0),
        island_margin=margin,
        area_weight=0.0,
        correct_aspect=True,
        scale_to_bounds=True,
    )
    bpy.ops.object.mode_set(mode="OBJECT")

    # Restore primary texture UV as active & active_render
    mesh.uv_layers.active = uv_tex
    uv_tex.active_render = True
