"""Locked 4:1 late-afternoon golden sun, indigo sky gradient, Firewatch haze, and camera helpers."""

from __future__ import annotations

import math
from typing import Sequence

import bpy
from mathutils import Euler, Vector

from config import LIGHTING_RIG, PALETTE, hex_to_linear


def setup_golden_hour_rig(scene: bpy.types.Scene, include_haze: bool = True) -> dict[str, bpy.types.Object]:
    """Install the locked 4:1 late-afternoon coastal lighting rig into `scene`."""
    # Color management: AgX neutral punchy response without blown highlights
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Base Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Gradient World (Zenith #3B557A, Horizon #E6A96E, Nadir #283A56)
    world = scene.world or bpy.data.worlds.new("Barco_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    out.location = (600, 0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.location = (350, 0)
    bg.inputs["Strength"].default_value = LIGHTING_RIG["sky_strength"]

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-550, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-350, 0)
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.location = (-150, 0)
    map_r.inputs["From Min"].default_value = -0.35
    map_r.inputs["From Max"].default_value = 0.65
    map_r.inputs["To Min"].default_value = 0.0
    map_r.inputs["To Max"].default_value = 1.0
    map_r.clamp = True

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (80, 0)
    el = ramp.color_ramp.elements
    el[0].position = 0.0
    el[0].color = hex_to_linear(LIGHTING_RIG["sky_nadir"])
    el[1].position = 1.0
    el[1].color = hex_to_linear(LIGHTING_RIG["sky_zenith"])
    horizon = ramp.color_ramp.elements.new(0.36)
    horizon.color = hex_to_linear(LIGHTING_RIG["sky_horizon"])

    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Sun Key: Azimuth 220 deg (SW -> NE diagonal shadows), Elevation 22 deg
    sun_data = bpy.data.lights.new("Barco_SunKey", type="SUN")
    sun_data.color = hex_to_linear(LIGHTING_RIG["sun_color"])[:3]
    sun_data.energy = LIGHTING_RIG["sun_strength"]
    sun_data.angle = math.radians(LIGHTING_RIG["sun_angle_deg"])
    sun_obj = bpy.data.objects.new("Barco_SunKey", sun_data)
    scene.collection.objects.link(sun_obj)

    az = math.radians(LIGHTING_RIG["sun_azimuth_deg"])
    el_rad = math.radians(LIGHTING_RIG["sun_elevation_deg"])
    # Direction FROM sun toward origin: sun sits at SW (az=220 deg)
    sun_pos = Vector((
        math.cos(el_rad) * math.cos(az),
        math.cos(el_rad) * math.sin(az),
        math.sin(el_rad),
    )) * 60.0
    sun_obj.location = sun_pos
    sun_obj.rotation_euler = (-sun_pos).to_track_quat("-Z", "Y").to_euler()

    # Optional Firewatch mist pass depth haze via Blender 5.x compositing_node_group
    if include_haze:
        scene.view_layers[0].use_pass_mist = True
        world.mist_settings.use_mist = True
        world.mist_settings.start = LIGHTING_RIG["mist_start"]
        world.mist_settings.depth = LIGHTING_RIG["mist_depth"]
        world.mist_settings.falloff = "QUADRATIC"

    return {"sun": sun_obj}


def add_engine_room_lamps(scene: bpy.types.Scene) -> list[bpy.types.Object]:
    """Add 5 warm amber bulkhead point lights (#FFB85C, 120W) inside Engine Room & Hatch."""
    positions = [
        ("EngineLamp_West", (-6.0, 0.0, -0.75)),
        ("EngineLamp_CenterW", (-2.0, -1.8, -0.85)),
        ("EngineLamp_CenterE", (2.0, 1.8, -0.85)),
        ("EngineLamp_East", (6.0, 0.0, -0.75)),
        ("EngineLamp_HatchLip", (2.4, -3.5, -0.65)),
    ]
    lamps = []
    col = hex_to_linear(PALETTE["engine_lamp"])[:3]
    for name, loc in positions:
        ldata = bpy.data.lights.new(name, type="POINT")
        ldata.color = col
        ldata.energy = 120.0
        ldata.shadow_soft_size = 0.25
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        scene.collection.objects.link(lobj)
        lamps.append(lobj)
    return lamps


def create_camera(
    scene: bpy.types.Scene,
    name: str,
    pos: Sequence[float],
    target: Sequence[float],
    fov_deg: float | None = 90.0,
    ortho_scale: float | None = None,
) -> bpy.types.Object:
    """Create and aim a Blender camera at `target` (perspective FOV or orthographic scale)."""
    cam_data = bpy.data.cameras.new(name)
    cam_data.clip_start = 0.1
    cam_data.clip_end = 1000.0
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens_unit = "FOV"
        cam_data.angle = math.radians(fov_deg or 90.0)
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(pos)
    direction = Vector(target) - Vector(pos)
    if abs(direction.normalized().z) > 0.999:
        # Top-down ortho: orient +X East to screen right, +Y North to screen up
        cam_obj.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    else:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return cam_obj
