#!/usr/bin/env python3
"""Headless Blender CLI script to generate a stylized low-poly taco prop (.glb).

Run on macOS (or Linux x86_64 with Blender 5.x):
  blender --background --python tools/blender/generate_test_taco.py -- /tmp/test-taco.glb
"""

import math
import sys

import bmesh
import bpy


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name: str, rgba: tuple[float, float, float, float], roughness: float = 0.7):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def create_taco_shell():
    mesh = bpy.data.meshes.new("TacoShellMesh")
    obj = bpy.data.objects.new("TacoShell", mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    radius = 0.14
    length = 0.28
    segments = 16
    rings = []
    for z_idx, z_val in enumerate((-length * 0.5, length * 0.5)):
        ring = []
        for seg in range(segments + 1):
            angle = math.pi * (seg / segments)
            x_val = math.cos(angle) * radius * 0.65
            y_val = -math.sin(angle) * radius
            ring.append(bm.verts.new((x_val, y_val, z_val)))
        rings.append(ring)
    for seg in range(segments):
        bm.faces.new((rings[0][seg], rings[0][seg + 1], rings[1][seg + 1], rings[1][seg]))
    bm.to_mesh(mesh)
    bm.free()

    solidify = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    solidify.thickness = 0.014
    obj.data.materials.append(make_material("Tortilla", (0.86, 0.66, 0.24, 1.0), 0.75))
    return obj


def create_fillings():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.055, location=(0.0, -0.05, 0.0))
    filling = bpy.context.active_object
    filling.name = "TacoFilling"
    filling.scale = (0.8, 0.7, 2.0)
    filling.data.materials.append(make_material("Filling", (0.38, 0.17, 0.08, 1.0), 0.85))

    bpy.ops.mesh.primitive_cube_add(size=0.04, location=(0.0, -0.01, 0.0))
    lettuce = bpy.context.active_object
    lettuce.name = "TacoLettuce"
    lettuce.scale = (1.1, 0.4, 5.2)
    lettuce.data.materials.append(make_material("Lettuce", (0.20, 0.62, 0.18, 1.0), 0.65))
    return filling, lettuce


def main() -> None:
    argv = sys.argv
    output = argv[argv.index("--") + 1] if "--" in argv else "/tmp/test-taco.glb"
    clear_scene()
    create_taco_shell()
    create_fillings()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=output, export_format="GLB", export_apply=True)
    print(f"PASS: exported procedural taco prop -> {output}")


if __name__ == "__main__":
    main()
