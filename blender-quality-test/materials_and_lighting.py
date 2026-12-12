"""materials_and_lighting.py — Stylized EEVEE shaders for Bedrooms, Steel Vaults, Tokyo Neon & Sunset Beach."""
from pathlib import Path
import bpy
from mathutils import Vector
from compat_bpy import set_bsdf_input, link_obj

TEX_DIR = Path(__file__).resolve().parent / "textures"
try:
    import textures_data as _td
    _td.materialize(str(Path(__file__).resolve().parent))
except Exception:
    pass


def _load_image(filename, colorspace="sRGB"):
    path = TEX_DIR / filename
    if not path.exists():
        return None
    img = bpy.data.images.load(str(path), check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img


def make_principled_mat(name, base_color, roughness=0.45, metallic=0.0, specular=0.5,
                        subsurface=0.0, coat=0.0, emission=None, emission_strength=0.0, alpha=1.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        set_bsdf_input(bsdf, "Base Color", (*base_color[:3], 1.0))
        set_bsdf_input(bsdf, "Roughness", roughness)
        set_bsdf_input(bsdf, "Metallic", metallic)
        set_bsdf_input(bsdf, ["Specular IOR Level", "Specular"], specular)
        if subsurface > 0.0:
            set_bsdf_input(bsdf, ["Subsurface Weight", "Subsurface"], subsurface)
            set_bsdf_input(bsdf, "Subsurface Scale", 0.015)
        if coat > 0.0:
            set_bsdf_input(bsdf, ["Coat Weight", "Clearcoat"], coat)
            set_bsdf_input(bsdf, ["Coat Roughness", "Clearcoat Roughness"], 0.10)
        if emission is not None and emission_strength > 0.0:
            set_bsdf_input(bsdf, ["Emission Color", "Emission"], (*emission[:3], 1.0))
            set_bsdf_input(bsdf, "Emission Strength", emission_strength)
        if alpha < 1.0:
            set_bsdf_input(bsdf, "Alpha", alpha)
            if hasattr(mat, "blend_method"):
                mat.blend_method = "BLEND"
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "BLENDED"
    return mat


def make_emission_mat(name, color, strength=5.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*color[:3], 1.0)
    emit.inputs["Strength"].default_value = float(strength)
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_image_emission_mat(name, filename, strength=3.5, fallback_color=(0.1, 0.8, 1.0)):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    img = _load_image(filename, "sRGB")
    if img is not None:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    else:
        emit.inputs["Color"].default_value = (*fallback_color[:3], 1.0)
    emit.inputs["Strength"].default_value = float(strength)
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_fabric_mat(name, base_color, roughness=0.68):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    bump = nt.nodes.new("ShaderNodeBump")

    noise.inputs["Scale"].default_value = 160.0
    noise.inputs["Detail"].default_value = 4.0
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.002

    set_bsdf_input(bsdf, "Base Color", (*base_color[:3], 1.0))
    set_bsdf_input(bsdf, "Roughness", roughness)
    set_bsdf_input(bsdf, ["Sheen Weight", "Sheen"], 0.30)

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_concrete_mat(name="Mat_Concrete", tint=(0.14, 0.15, 0.17), wet_puddles=False):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 3.2
    n_macro.inputs["Detail"].default_value = 8.0
    n_macro.inputs["Roughness"].default_value = 0.65

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.22
    ramp_c.color_ramp.elements[0].color = (tint[0] * 0.55, tint[1] * 0.55, tint[2] * 0.55, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.78
    ramp_c.color_ramp.elements[1].color = (tint[0] * 1.35, tint[1] * 1.35, tint[2] * 1.35, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.02

    nt.links.new(tc.outputs["Object"], n_macro.inputs["Vector"])
    nt.links.new(n_macro.outputs["Fac"], ramp_c.inputs["Fac"])
    nt.links.new(n_macro.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(ramp_c.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if wet_puddles:
        n_wet = nt.nodes.new("ShaderNodeTexNoise")
        n_wet.inputs["Scale"].default_value = 0.75
        n_wet.inputs["Detail"].default_value = 5.0
        ramp_r = nt.nodes.new("ShaderNodeValToRGB")
        ramp_r.color_ramp.elements[0].position = 0.42
        ramp_r.color_ramp.elements[0].color = (0.06, 0.06, 0.06, 1.0)
        ramp_r.color_ramp.elements[1].position = 0.58
        ramp_r.color_ramp.elements[1].color = (0.55, 0.55, 0.55, 1.0)
        nt.links.new(tc.outputs["Object"], n_wet.inputs["Vector"])
        nt.links.new(n_wet.outputs["Fac"], ramp_r.inputs["Fac"])
        nt.links.new(ramp_r.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        set_bsdf_input(bsdf, "Roughness", 0.76)

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_building_windows_mat(name="Mat_Tokyo_Building"):
    """Procedural dark skyscraper facade with glowing warm & cyan lit window grids!"""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.15
    brick.inputs["Mortar Size"].default_value = 0.14
    brick.inputs["Mortar Smooth"].default_value = 0.02
    brick.inputs["Brick Width"].default_value = 0.55
    brick.inputs["Row Height"].default_value = 0.38
    brick.inputs["Color1"].default_value = (1.0, 0.85, 0.55, 1.0)
    brick.inputs["Color2"].default_value = (0.04, 0.05, 0.08, 1.0)
    brick.inputs["Mortar"].default_value = (0.03, 0.035, 0.055, 1.0)

    # Mask out mortar so only lit window rectangles emit warm light
    ramp_emit = nt.nodes.new("ShaderNodeValToRGB")
    ramp_emit.color_ramp.elements[0].position = 0.35
    ramp_emit.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_emit.color_ramp.elements[1].position = 0.65
    ramp_emit.color_ramp.elements[1].color = (1.0, 0.82, 0.48, 1.0)

    set_bsdf_input(bsdf, "Base Color", (0.045, 0.055, 0.085, 1.0))
    set_bsdf_input(bsdf, "Roughness", 0.55)
    set_bsdf_input(bsdf, "Emission Strength", 2.4)

    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], ramp_emit.inputs["Fac"])
    nt.links.new(ramp_emit.outputs["Color"], bsdf.inputs["Emission Color"] if "Emission Color" in bsdf.inputs else bsdf.inputs["Emission"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_sunset_sky_dome_mat(name="Mat_Sunset_Sky"):
    """Warm golden-hour beach gradient dome: deep twilight plum zenith -> peach horizon -> glowing gold."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")

    cr = ramp.color_ramp
    cr.elements[0].position = 0.02
    cr.elements[0].color = (1.0, 0.48, 0.18, 1.0)     # Glowing peach-gold horizon
    e1 = cr.elements.new(0.18)
    e1.color = (0.98, 0.62, 0.36, 1.0)                # Warm apricot sky
    e2 = cr.elements.new(0.42)
    e2.color = (0.45, 0.36, 0.56, 1.0)                # Dusk lavender mid-sky
    cr.elements[1].position = 0.78
    cr.elements[1].color = (0.12, 0.18, 0.38, 1.0)    # Deep evening sky blue

    emit.inputs["Strength"].default_value = 1.25
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # Map Z in [0..30] onto [0..1]
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 26.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_ocean_water_mat(name="Mat_Sunset_Ocean"):
    """Reflective rippling sunset ocean catching golden sun shimmer."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    bump = nt.nodes.new("ShaderNodeBump")

    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 6.0
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.04

    set_bsdf_input(bsdf, "Base Color", (0.04, 0.16, 0.28, 1.0))
    set_bsdf_input(bsdf, "Roughness", 0.10)
    set_bsdf_input(bsdf, ["Specular IOR Level", "Specular"], 0.85)

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_striped_chair_mat(name="Mat_Beach_Stripes"):
    """Crisp blue-and-white resort lounger fabric stripes."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 6.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.94, 0.96, 0.99, 1.0)
    ramp.color_ramp.elements[1].position = 0.50
    ramp.color_ramp.elements[1].color = (0.09, 0.42, 0.86, 1.0)

    set_bsdf_input(bsdf, "Roughness", 0.72)
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_light(name, light_type="AREA", location=(0, 0, 2), energy=100.0,
              color=(1.0, 1.0, 1.0), size=1.0, spot_size=1.0, target=None, collection=None):
    ldata = bpy.data.lights.new(name=name, type=light_type)
    ldata.energy = float(energy)
    ldata.color = color[:3]
    if light_type == "AREA":
        ldata.size = float(size)
    elif light_type == "POINT":
        ldata.shadow_soft_size = float(size)
    elif light_type == "SPOT":
        ldata.spot_size = float(spot_size)
        ldata.spot_blend = 0.40
        ldata.shadow_soft_size = float(size)

    lobj = bpy.data.objects.new(name, ldata)
    lobj.location = Vector(location)
    if target is not None:
        direction = Vector(target) - Vector(location)
        if direction.length > 1e-5:
            lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return link_obj(lobj, collection)
