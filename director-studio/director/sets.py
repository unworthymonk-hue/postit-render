"""Stage: PBR floors and walls, wall signs, per-shot HDRI worlds, and lights.

Textures use Object coordinates with a Mapping node set to 1 / tile size, so PBR
maps tile at real-world scale. A single full-plane image never stretches.
"""
from __future__ import annotations
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

import compat_bpy
import config
import light_preset_data
import props

_images: dict = {}


def _image(path: Path, colorspace: str):
    key = (str(path), colorspace)
    if key not in _images:
        img = bpy.data.images.load(str(path), check_existing=True)
        img.colorspace_settings.name = colorspace
        _images[key] = img
    return _images[key]


def basis_quat(normal, up=(0.0, 0.0, 1.0)):
    """Rotation whose local Z is `normal` and whose local Y is as close to `up` as possible."""
    z = Vector(normal).normalized()
    x = Vector(up).cross(z)
    if x.length < 1e-6:
        x = Vector((1.0, 0.0, 0.0))
    x.normalize()
    y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_quaternion()


def make_plane(name: str, width: float, height: float, location, normal, material, up=(0, 0, 1)):
    hx, hy = width / 2.0, height / 2.0
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0)], [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(location)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = basis_quat(normal, up)
    obj.data.materials.append(material)
    return obj


def pbr_material(name: str, tex_set: dict, tile_m: float):
    """Principled material from colour, normal and roughness maps, tiled in object space."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    coords = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.0 / tile_m, 1.0 / tile_m, 1.0)
    links.new(coords.outputs["Object"], mapping.inputs["Vector"])

    col = nodes.new("ShaderNodeTexImage")
    col.image = _image(tex_set["color"], "sRGB")
    links.new(mapping.outputs["Vector"], col.inputs["Vector"])
    links.new(col.outputs["Color"], bsdf.inputs["Base Color"])

    rough = nodes.new("ShaderNodeTexImage")
    rough.image = _image(tex_set["roughness"], "Non-Color")
    links.new(mapping.outputs["Vector"], rough.inputs["Vector"])
    links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])

    nor = nodes.new("ShaderNodeTexImage")
    nor.image = _image(tex_set["normal"], "Non-Color")
    links.new(mapping.outputs["Vector"], nor.inputs["Vector"])
    nmap = nodes.new("ShaderNodeNormalMap")
    links.new(nor.outputs["Color"], nmap.inputs["Color"])
    links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat, mapping


def build_floor_and_walls(origin: Vector, fwd: Vector, tex_set: dict, walls: bool):
    """Floor plus, for interior sets, a back wall the hero stands in front of."""
    floor_mat, floor_map = pbr_material(f"floor_{origin.x:.0f}", tex_set, tile_m=2.0)
    floor = make_plane(f"floor_{origin.x:.0f}", 40.0, 40.0, origin, (0, 0, 1), floor_mat, up=(0, 1, 0))
    wall_map = None
    if walls:
        wall_mat, wall_map = pbr_material(f"wall_{origin.x:.0f}", tex_set, tile_m=2.0)
        make_plane(f"wall_{origin.x:.0f}", 14.0, 6.0, origin - fwd * 3.0 + Vector((0, 0, 3.0)),
                   fwd, wall_mat)
    return floor, floor_map, wall_map


def add_wall_sign(origin: Vector, fwd: Vector, right: Vector, rgb=(1.0, 0.05, 0.02)):
    """Emissive wall sign. Captions must stay clear of it, and the layout check uses its box."""
    mat = props.flat_material(f"sign_{origin.x:.0f}", rgb, emission=3.0)
    loc = origin - fwd * 2.94 + right * 1.1 + Vector((0, 0, 1.9))
    return make_plane(f"sign_{origin.x:.0f}", 0.9, 0.36, loc, fwd, mat)


def build_world(scene, shot_worlds: list[dict]) -> None:
    """One world, one HDRI per shot. Mix Shader nodes switch skies with CONSTANT key frames.

    Each shot_worlds entry is {"hdri": Path, "frames": (start, end)}.
    """
    world = bpy.data.worlds.new("ShortsWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputWorld")

    prev = None
    for i, entry in enumerate(shot_worlds):
        env = nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(entry["hdri"]), check_existing=True)
        bg = nodes.new("ShaderNodeBackground")
        bg.inputs["Strength"].default_value = 1.0
        links.new(env.outputs["Color"], bg.inputs["Color"])
        if prev is None:
            prev = bg
            continue
        mix = nodes.new("ShaderNodeMixShader")
        links.new(prev.outputs[0], mix.inputs[1])
        links.new(bg.outputs[0], mix.inputs[2])
        start, end = entry["frames"]
        for frame, value in ((max(0, start - 1), 0.0), (start, 1.0), (end, 1.0), (end + 1, 0.0)):
            mix.inputs["Fac"].default_value = value
            mix.inputs["Fac"].keyframe_insert("default_value", frame=frame)
        prev = mix
    links.new(prev.outputs[0], out.inputs["Surface"])
    if nt.animation_data and nt.animation_data.action:
        for fc in compat_bpy.fcurves_of(nt.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def build_lights(origin: Vector, fwd: Vector, right: Vector, name: str) -> list:
    """Lights for a shot: a named signature preset, or one of the palette key/rim rigs."""
    if name in light_preset_data.PRESETS:
        return _build_preset(origin, fwd, right, name)
    pal = config.LIGHT_PALETTES[name]
    up = Vector((0, 0, 1))
    key = _make_light(f"key_{origin.x:.0f}", "AREA", origin + right * 1.6 + fwd * 2.6 + up * 2.2,
                      origin + up * 1.0, pal["key"], pal["key_w"], size=2.2)
    rim = _make_light(f"rim_{origin.x:.0f}", "AREA", origin - fwd * 2.2 - right * 1.4 + up * 2.4,
                      origin + up * 1.2, pal["rim"], pal["rim_w"], size=1.2)
    return [key, rim]


def _build_preset(origin: Vector, fwd: Vector, right: Vector, name: str) -> list:
    subject = origin + Vector(light_preset_data.SUBJECT_OFFSET)
    tag = f"_{origin.x:.0f}"
    lights = []
    for lname, kind, offset, energy, colour, size, target in light_preset_data.PRESETS[name]:
        x, y, z = offset
        loc = origin + right * x - fwd * y + Vector((0, 0, z))  # v2 +y is behind the subject
        tgt = subject if target == "subject" else None
        lights.append(_make_light(f"{lname}{tag}", kind, loc, tgt, colour, energy, size=size))
    return lights


def _make_light(name, kind, location, target, colour, power, size):
    data = bpy.data.lights.new(name, kind)
    data.energy = float(power)
    data.color = tuple(colour[:3])
    if kind == "AREA":
        data.size = float(size)
    else:
        data.shadow_soft_size = float(size)
    compat_bpy.set_light_cutoff(data, config.LIGHT_CUTOFF_M)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    if target is not None:
        direction = (Vector(target) - Vector(location)).normalized()
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = direction.to_track_quat("-Z", "Y")
    return obj
