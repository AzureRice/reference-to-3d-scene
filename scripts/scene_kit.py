"""Reusable helpers for reference-driven Blender scene builds (Blender 4.x / 5.x).

Usage inside a build script:
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "<path-to-skill>", "scripts"))
    import scene_kit as kit

All helpers are deterministic where randomness is involved (pass a seed).
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector


def new_collection(name, parent=None):
    coll = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(coll)
    return coll


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_camera(name, loc, target, lens=50.0, ortho_scale=None, collection=None):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    (collection or bpy.context.scene.collection).objects.link(obj)
    obj.location = Vector(loc)
    if ortho_scale is not None:
        data.type = "ORTHO"
        data.ortho_scale = ortho_scale
    else:
        data.lens = lens
    data.clip_start = 0.05
    data.clip_end = 5000.0
    look_at(obj, target)
    return obj


def poisson_disk(width, height, count, min_dist, seed=0, center=(0.0, 0.0), existing=None, max_tries=80):
    """Deterministic Poisson-disk-ish points in a rectangle via dart throwing.

    Returns up to `count` (x, y) tuples. If the area cannot fit `count` points at
    `min_dist`, fewer are returned: relax `min_dist` or lower `count` rather than
    overlapping points.
    """
    rng = random.Random(seed)
    cx, cy = center
    x0, y0 = cx - width / 2.0, cy - height / 2.0
    fixed = [(float(p[0]), float(p[1])) for p in (existing or [])]
    placed = []
    md2 = float(min_dist) ** 2
    attempts = 0
    max_attempts = max(300, int(count) * int(max_tries))
    while len(placed) < count and attempts < max_attempts:
        attempts += 1
        x = rng.uniform(x0, x0 + width)
        y = rng.uniform(y0, y0 + height)
        ok = True
        for px, py in fixed:
            if (x - px) ** 2 + (y - py) ** 2 < md2:
                ok = False
                break
        if ok:
            for px, py in placed:
                if (x - px) ** 2 + (y - py) ** 2 < md2:
                    ok = False
                    break
        if ok:
            placed.append((x, y))
    return placed


def make_volume_material(name, color=(0.86, 0.90, 0.95), density=0.06, base_scale=0.02,
                         detail_scale=0.12, detail=6.0, threshold=(0.34, 0.62),
                         offset=(0.0, 0.0, 0.0), roughness=0.58):
    """True volumetric cloud/smoke material: Principled Volume driven by two 3D Noise
    textures multiplied together, thresholded by a ColorRamp, scaled by `density`.

    base_scale  : large cloud masses (per local unit; with add_volume_box local units are meters)
    detail_scale: small billow detail
    threshold   : (low, high) ramp positions to carve gaps out of the noise field
    offset      : shift the noise field (use a different offset/seed per cloud layer)
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (980, 0)
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.location = (700, 0)
    vol.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
    vol.inputs["Density"].default_value = 0.0
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.location = (700, 220)
    nt.links.new(transp.outputs[0], out.inputs["Surface"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-1150, 0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = (-950, 0)
    mp.inputs["Location"].default_value = offset
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.location = (-720, 140)
    n1.noise_dimensions = "3D"
    n1.inputs["Scale"].default_value = base_scale
    n1.inputs["Detail"].default_value = 3.0
    n1.inputs["Roughness"].default_value = roughness
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.location = (-720, -170)
    n2.noise_dimensions = "3D"
    n2.inputs["Scale"].default_value = detail_scale
    n2.inputs["Detail"].default_value = detail
    n2.inputs["Roughness"].default_value = roughness
    nt.links.new(mp.outputs["Vector"], n2.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY"
    mix.location = (-470, 0)
    nt.links.new(n1.outputs["Fac"], mix.inputs[0])
    nt.links.new(n2.outputs["Fac"], mix.inputs[1])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-260, 0)
    ramp.color_ramp.elements[0].position = threshold[0]
    ramp.color_ramp.elements[1].position = threshold[1]
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])

    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.location = (200, 0)
    mul.inputs[1].default_value = density
    nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    nt.links.new(mul.outputs[0], vol.inputs["Density"])
    return mat


def add_volume_box(name, size, location, material, collection=None):
    """A closed box (dimensions = size in meters) holding a volume material.
    Scale is baked into the mesh so the material's Object coordinates are in meters."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    obj = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(obj)
    obj.location = Vector(location)
    obj.display_type = "WIRE"
    return obj


def add_area_light(name, loc, target, energy=500.0, size=20.0, color=(1.0, 1.0, 1.0), collection=None):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = energy
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    (collection or bpy.context.scene.collection).objects.link(obj)
    obj.location = Vector(loc)
    look_at(obj, target)
    return obj


def add_sun(name, direction, energy=3.0, angle_deg=4.0, color=(1.0, 1.0, 1.0), collection=None):
    """`direction` is the light travel direction (from sun toward the scene)."""
    data = bpy.data.lights.new(name, type="SUN")
    data.energy = energy
    data.angle = math.radians(angle_deg)
    data.color = color
    obj = bpy.data.objects.new(name, data)
    (collection or bpy.context.scene.collection).objects.link(obj)
    d = Vector(direction)
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return obj


def world_color(scene, color=(0.32, 0.42, 0.58), strength=0.8):
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is None:
        bg = world.node_tree.nodes.new("ShaderNodeBackground")
        out = world.node_tree.nodes.get("World Output") or world.node_tree.nodes.new("ShaderNodeOutputWorld")
        world.node_tree.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
    bg.inputs["Strength"].default_value = strength
    return world


def enable_gpu(device_type="OPTIX"):
    prefs = bpy.context.preferences.addons.get("cycles")
    if not prefs or not hasattr(prefs, "preferences"):
        return False
    cp = prefs.preferences
    try:
        cp.compute_device_type = device_type
    except Exception:
        return False
    for d in cp.get_devices():
        d.use = (d.type == device_type)
    return True


def setup_cycles(scene, resolution=(1920, 1080), samples=64, denoise=True, device="GPU",
                 volume_step_rate=1.0, film_transparent=False):
    scene.render.engine = "CYCLES"
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = film_transparent
    try:
        scene.cycles.device = device
    except Exception:
        pass
    scene.cycles.samples = samples
    scene.cycles.use_denoising = denoise
    if hasattr(scene.cycles, "volume_step_rate"):
        scene.cycles.volume_step_rate = volume_step_rate
    return scene
