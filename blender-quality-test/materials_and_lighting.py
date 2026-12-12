"""materials_and_lighting.py — Stylized EEVEE shaders + per-shot lighting rigs.

All version-sensitive calls go through compat_bpy (Blender 4.2 - 5.3+).
Light energies live in the LIGHT_* dicts at the top so they are easy to tweak
after the first local test render.
"""
import math

import bpy

from compat_bpy import set_bsdf_input

# ---------------------------------------------------------------- tunables
LIGHT_NIGHT_ROOM = {
    "window": 140.0,
    "rim_cool": 260.0,
    "neon_magenta": 60.0,
    "ambient": 25.0,
    "desk_lamp": 50.0,
    "phone_key_on": 18.0,
}
LIGHT_GLOBE = {"key": 6000.0, "rim": 3500.0, "fill": 200.0}
LIGHT_XRAY = {"key": 900.0, "amber_rim": 1200.0, "cyan_accent": 450.0, "top": 500.0}
LIGHT_CORRIDOR = {"strip": 90.0, "backlight": 2500.0, "beacon_spot": 1800.0}


# ---------------------------------------------------------------- helpers
def _rgba(c):
    c = tuple(c)
    return c if len(c) == 4 else (c[0], c[1], c[2], 1.0)


def link_object(obj, collection=None):
    (collection or bpy.context.scene.collection).objects.link(obj)
    return obj


def _new_material(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return mat


def _ensure_principled(mat):
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if out is None:
        out = nt.nodes.new("ShaderNodeOutputMaterial")
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return bsdf, out


def enable_blend(mat):
    """Alpha-blended material across Blender 4.2 - 5.3+."""
    try:
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
    except Exception:
        pass
    try:
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"
    except Exception:
        pass


def hide_from_shadows(obj):
    """Transparent glow shells must not block lights."""
    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False


def hide_from_camera(obj):
    if hasattr(obj, "visible_camera"):
        obj.visible_camera = False


# ---------------------------------------------------------------- materials
def mat_principled(name, color, roughness=0.5, metallic=0.0, emission=None, emission_strength=0.0):
    mat = _new_material(name)
    bsdf, _ = _ensure_principled(mat)
    set_bsdf_input(bsdf, "Base Color", _rgba(color))
    set_bsdf_input(bsdf, "Roughness", roughness)
    set_bsdf_input(bsdf, "Metallic", metallic)
    if emission is not None:
        set_bsdf_input(bsdf, ["Emission Color", "Emission"], _rgba(emission))
        set_bsdf_input(bsdf, "Emission Strength", emission_strength)
    mat.diffuse_color = _rgba(color)
    return mat


def mat_emission(name, color, strength=3.0):
    mat = _new_material(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = _rgba(color)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mat.diffuse_color = _rgba(color)
    return mat


def emission_node(mat):
    return next((n for n in mat.node_tree.nodes if n.type == "EMISSION"), None)


def mat_black(name="Mat_PureBlack"):
    return mat_emission(name, (0.0, 0.0, 0.0, 1.0), 0.0)


def mat_fresnel_shell(name, color, strength=3.2, blend=0.35, base_alpha=0.14):
    """Edge-glowing translucent shell (Recipe 1 generalised: amber X-ray, cyan atmosphere)."""
    mat = _new_material(name)
    enable_blend(mat)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    ramp = nt.nodes.new("ShaderNodeValToRGB")

    lw.inputs["Blend"].default_value = blend
    ramp.color_ramp.elements[0].position = 0.08
    ramp.color_ramp.elements[0].color = (base_alpha, base_alpha, base_alpha, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    emit.inputs["Color"].default_value = _rgba(color)
    emit.inputs["Strength"].default_value = strength

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mat.diffuse_color = _rgba(color)
    return mat


def make_xray_amber_material(name="Mat_XRay_Amber", color=(1.0, 0.48, 0.06, 1.0)):
    return mat_fresnel_shell(name, color, strength=3.2, blend=0.35, base_alpha=0.14)


def mat_starfield(name="Mat_Starfield"):
    mat = _new_material(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    em_sky = nt.nodes.new("ShaderNodeEmission")
    em_star = nt.nodes.new("ShaderNodeEmission")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    ramp = nt.nodes.new("ShaderNodeValToRGB")

    em_sky.inputs["Color"].default_value = (0.004, 0.007, 0.022, 1.0)
    em_sky.inputs["Strength"].default_value = 1.0
    em_star.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1.0)
    em_star.inputs["Strength"].default_value = 4.0

    noise.inputs["Scale"].default_value = 900.0
    noise.inputs["Detail"].default_value = 0.0
    noise.inputs["Roughness"].default_value = 0.5

    ramp.color_ramp.elements[0].position = 0.72
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.76
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(em_sky.outputs["Emission"], mix.inputs[1])
    nt.links.new(em_star.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def mat_concrete(name, tint=(0.16, 0.16, 0.17, 1.0), roughness=0.85, brick_scale=1.0):
    mat = _new_material(name)
    nt = mat.node_tree
    bsdf, _ = _ensure_principled(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    bump = nt.nodes.new("ShaderNodeBump")
    brick = nt.nodes.new("ShaderNodeTexBrick")

    noise.inputs["Scale"].default_value = 7.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.6
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.05

    brick.inputs["Color1"].default_value = _rgba(tint)
    brick.inputs["Color2"].default_value = _rgba((tint[0] * 0.78, tint[1] * 0.78, tint[2] * 0.8, 1.0))
    brick.inputs["Mortar"].default_value = (0.03, 0.03, 0.035, 1.0)
    brick.inputs["Scale"].default_value = brick_scale
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Brick Width"].default_value = 1.6
    brick.inputs["Row Height"].default_value = 0.8

    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    set_bsdf_input(bsdf, "Roughness", roughness)
    mat.diffuse_color = _rgba(tint)
    return mat


def mat_ocean(name="Mat_Ocean"):
    return mat_principled(name, (0.01, 0.07, 0.22, 1.0), roughness=0.12, metallic=0.0)


def mat_land(name="Mat_Land"):
    """Transparent shell showing stylized green/tan continents driven by a noise mask."""
    mat = _new_material(name)
    enable_blend(mat)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    mask = nt.nodes.new("ShaderNodeValToRGB")
    tint = nt.nodes.new("ShaderNodeValToRGB")

    noise.inputs["Scale"].default_value = 1.7
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.55

    mask.color_ramp.elements[0].position = 0.50
    mask.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    mask.color_ramp.elements[1].position = 0.52
    mask.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    tint.color_ramp.elements[0].position = 0.50
    tint.color_ramp.elements[0].color = (0.62, 0.52, 0.28, 1.0)
    tint.color_ramp.elements[1].position = 0.70
    tint.color_ramp.elements[1].color = (0.08, 0.38, 0.12, 1.0)

    set_bsdf_input(bsdf, "Roughness", 0.8)

    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mask.inputs["Fac"])
    nt.links.new(noise.outputs["Fac"], tint.inputs["Fac"])
    nt.links.new(tint.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(mask.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def mat_phone_screen(name="Mat_PhoneScreen"):
    """Procedural dark-mode contact-list look (no Pillow / external textures needed)."""
    mat = _new_material(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    coord = nt.nodes.new("ShaderNodeTexCoord")

    brick.inputs["Color1"].default_value = (0.10, 0.45, 1.0, 1.0)
    brick.inputs["Color2"].default_value = (0.55, 0.85, 1.0, 1.0)
    brick.inputs["Mortar"].default_value = (0.01, 0.02, 0.05, 1.0)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Brick Width"].default_value = 0.7
    brick.inputs["Row Height"].default_value = 0.09
    em.inputs["Strength"].default_value = 1.6

    nt.links.new(coord.outputs["Generated"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def mat_dust(name="Mat_Dust"):
    """Soft grey dust puff; Mix factor (inputs[0]) is animated by the VFX builder."""
    mat = _new_material(name)
    enable_blend(mat)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (0.45, 0.42, 0.40, 1.0)
    mix.inputs[0].default_value = 0.0
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(diff.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def mat_window_sky(name="Mat_WindowSky"):
    """Night-sky gradient (purple horizon -> deep blue) for the bedroom window."""
    mat = _new_material(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.42, 0.10, 0.38, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0.03, 0.06, 0.30, 1.0)
    em.inputs["Strength"].default_value = 1.4
    nt.links.new(coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------- lights
def add_light(name, kind, loc, energy, color=(1.0, 1.0, 1.0), size=0.5, size_y=None,
              parent=None, spot_size=0.9, spot_blend=0.5, cast_shadow=True):
    data = bpy.data.lights.new(name, kind)
    data.energy = energy
    data.color = tuple(color[:3])
    if kind == "AREA":
        data.shape = "RECTANGLE" if size_y else "SQUARE"
        data.size = size
        if size_y:
            data.size_y = size_y
    elif kind == "POINT":
        data.shadow_soft_size = size
    elif kind == "SPOT":
        data.shadow_soft_size = size
        data.spot_size = spot_size
        data.spot_blend = spot_blend
    if hasattr(data, "use_shadow"):
        data.use_shadow = cast_shadow
    obj = bpy.data.objects.new(name, data)
    link_object(obj)
    obj.location = loc
    if parent is not None:
        obj.parent = parent
    return obj


def aim_at(obj, target):
    c = obj.constraints.new("TRACK_TO")
    c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return c


def make_empty(name, loc, parent=None, size=0.1):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = size
    link_object(e)
    e.location = loc
    if parent is not None:
        e.parent = parent
    return e


# ---------------------------------------------------------------- shot rigs
def lights_night_room(origin, rig, phone):
    """Cool-blue phone key on the face, cool rim separation, window glow, warm desk lamp."""
    ox, oy, oz = origin
    L = LIGHT_NIGHT_ROOM
    head = rig["head"]
    lights = {}

    w = add_light("L1_Window", "AREA", (ox + 0.6, oy + 3.0, 1.7), L["window"],
                  (0.32, 0.42, 1.0), size=1.9, size_y=1.3)
    aim_at(w, head)

    rim = add_light("L1_RimCool", "AREA", (ox - 1.9, oy + 2.2, 2.2), L["rim_cool"],
                    (0.35, 0.6, 1.0), size=1.2)
    aim_at(rim, head)

    add_light("L1_NeonMagenta", "POINT", (ox + 2.7, oy + 0.5, 2.0), L["neon_magenta"],
              (1.0, 0.15, 0.5), size=0.2)
    add_light("L1_Ambient", "POINT", (ox, oy - 1.0, 2.7), L["ambient"], (0.4, 0.5, 0.9), size=0.6)
    add_light("L1_DeskLamp", "POINT", (ox - 2.0, oy + 2.5, 1.25), L["desk_lamp"], (1.0, 0.7, 0.4), size=0.15)

    key = add_light("L1_PhoneKey", "AREA", (0.0, 0.03, 0.07), 0.5, (0.35, 0.6, 1.0),
                    size=0.25, parent=phone["pivot"])
    aim_at(key, head)
    lights["phone_key"] = key
    return lights


def lights_globe(origin, center_empty):
    cx, cy, cz = origin
    L = LIGHT_GLOBE
    key = add_light("L2_Key", "AREA", (cx - 6.0, cy - 9.0, cz + 6.0), L["key"], (1.0, 0.95, 0.9), size=7.0)
    aim_at(key, center_empty)
    rim = add_light("L2_Rim", "AREA", (cx + 7.0, cy + 8.0, cz + 3.0), L["rim"], (0.3, 0.7, 1.0), size=6.0)
    aim_at(rim, center_empty)
    fill = add_light("L2_Fill", "POINT", (cx - 9.0, cy - 12.0, cz - 3.0), L["fill"], (0.4, 0.5, 1.0), size=2.0)
    return [key, rim, fill]


def lights_xray(origin, center_empty):
    cx, cy, cz = origin
    L = LIGHT_XRAY
    key = add_light("L3_Key", "AREA", (cx - 5.0, cy - 5.0, cz + 4.0), L["key"], (1.0, 1.0, 1.0), size=3.0)
    aim_at(key, center_empty)
    rim = add_light("L3_AmberRim", "AREA", (cx + 4.0, cy + 5.0, cz + 3.0), L["amber_rim"], (1.0, 0.55, 0.12), size=3.0)
    aim_at(rim, center_empty)
    acc = add_light("L3_CyanAccent", "AREA", (cx + 5.0, cy - 4.0, cz + 1.0), L["cyan_accent"], (0.2, 0.9, 1.0), size=2.0)
    aim_at(acc, center_empty)
    top = add_light("L3_Top", "AREA", (cx, cy - 1.0, cz + 6.0), L["top"], (1.0, 0.95, 0.9), size=3.0)
    aim_at(top, center_empty)
    return [key, rim, acc, top]
