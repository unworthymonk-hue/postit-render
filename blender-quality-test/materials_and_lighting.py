"""materials_and_lighting.py — Stylized EEVEE shaders & lighting helpers."""
import bpy
from mathutils import Vector
from compat_bpy import set_bsdf_input, link_obj


def make_principled_mat(name, base_color, roughness=0.45, metallic=0.0, specular=0.5,
                        subsurface=0.0, emission=None, emission_strength=0.0, alpha=1.0):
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
            set_bsdf_input(bsdf, "Subsurface Scale", 0.02)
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


def make_pure_black_mat(name="Mat_PureBlack"):
    return make_emission_mat(name, (0.0, 0.0, 0.0), strength=0.0)


def make_xray_amber_mat(name="Mat_XRay_Amber", color=(1.0, 0.45, 0.05, 1.0), strength=3.4):
    """Translucent glowing Amber Fresnel X-Ray shell shader (signature mechanical cutaway look)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"

    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    ramp = nt.nodes.new("ShaderNodeValToRGB")

    lw.inputs["Blend"].default_value = 0.36
    ramp.color_ramp.elements[0].position = 0.06
    ramp.color_ramp.elements[0].color = (0.12, 0.12, 0.12, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    emit.inputs["Color"].default_value = (*color[:3], 1.0)
    emit.inputs["Strength"].default_value = float(strength)

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_atmosphere_halo_mat(name="Mat_Globe_Atmosphere", color=(0.24, 0.80, 1.0, 1.0), strength=2.6):
    """Soft cyan Fresnel rim glow around the 3D stylized globe."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    ramp = nt.nodes.new("ShaderNodeValToRGB")

    lw.inputs["Blend"].default_value = 0.25
    ramp.color_ramp.elements[0].position = 0.38
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.92
    ramp.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1.0)

    emit.inputs["Color"].default_value = (*color[:3], 1.0)
    emit.inputs["Strength"].default_value = float(strength)

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_starfield_mat(name="Mat_Starfield"):
    """Procedural deep starry space backdrop for the 3D Globe enclosed sphere."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    ramp = nt.nodes.new("ShaderNodeValToRGB")

    vor.inputs["Scale"].default_value = 95.0
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.88, 0.94, 1.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.075
    ramp.color_ramp.elements[1].color = (0.004, 0.007, 0.015, 1.0)

    emit.inputs["Strength"].default_value = 1.6

    nt.links.new(tex_coord.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_stylized_globe_mat(name="Mat_Stylized_Globe"):
    """Single-shader stylized Earth: crisp procedural continents, desert regions, glossy ocean & relief bump."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")

    noise_land = nt.nodes.new("ShaderNodeTexNoise")
    noise_land.inputs["Scale"].default_value = 2.6
    noise_land.inputs["Detail"].default_value = 7.0
    noise_land.inputs["Roughness"].default_value = 0.58

    ramp_color = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp_color.color_ramp
    cr.elements[0].position = 0.47
    cr.elements[0].color = (0.055, 0.22, 0.44, 1.0)  # Deep ocean
    e_coast = cr.elements.new(0.495)
    e_coast.color = (0.09, 0.34, 0.56, 1.0)           # Shallow turquoise shelf
    e_land = cr.elements.new(0.51)
    e_land.color = (0.28, 0.56, 0.24, 1.0)            # Stylized green land
    cr.elements[1].position = 0.67
    cr.elements[1].color = (0.76, 0.68, 0.44, 1.0)    # Warm desert / highland

    ramp_rough = nt.nodes.new("ShaderNodeValToRGB")
    ramp_rough.color_ramp.elements[0].position = 0.49
    ramp_rough.color_ramp.elements[0].color = (0.22, 0.22, 0.22, 1.0)  # Glossy water
    ramp_rough.color_ramp.elements[1].position = 0.52
    ramp_rough.color_ramp.elements[1].color = (0.78, 0.78, 0.78, 1.0)  # Matte continents

    ramp_bump = nt.nodes.new("ShaderNodeValToRGB")
    ramp_bump.color_ramp.elements[0].position = 0.495
    ramp_bump.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_bump.color_ramp.elements[1].position = 0.53
    ramp_bump.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.05

    nt.links.new(tex_coord.outputs["Object"], noise_land.inputs["Vector"])
    nt.links.new(noise_land.outputs["Fac"], ramp_color.inputs["Fac"])
    nt.links.new(noise_land.outputs["Fac"], ramp_rough.inputs["Fac"])
    nt.links.new(noise_land.outputs["Fac"], ramp_bump.inputs["Fac"])
    nt.links.new(ramp_color.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(ramp_rough.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(ramp_bump.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_concrete_mat(name="Mat_Concrete", tint=(0.14, 0.16, 0.19)):
    """Procedural weathered dark concrete with subtle multi-scale surface bump."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bump = nt.nodes.new("ShaderNodeBump")

    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (tint[0] * 0.65, tint[1] * 0.65, tint[2] * 0.65, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (tint[0] * 1.25, tint[1] * 1.25, tint[2] * 1.25, 1.0)

    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.02

    set_bsdf_input(bsdf, "Roughness", 0.72)

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_phone_screen_mat(name="Mat_Phone_Screen"):
    """Procedural glowing dark-mode messaging screen with glowing alert card."""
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

    # Vertical gradient resembling dark UI header + bright glowing photo bubble + dark footer
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.04, 0.07, 0.14, 1.0)
    e1 = cr.elements.new(0.28)
    e1.color = (0.14, 0.45, 0.85, 1.0)
    e2 = cr.elements.new(0.42)
    e2.color = (0.76, 0.90, 1.0, 1.0)
    e3 = cr.elements.new(0.75)
    e3.color = (0.65, 0.84, 1.0, 1.0)
    cr.elements[1].position = 0.84
    cr.elements[1].color = (0.05, 0.09, 0.18, 1.0)

    emit.inputs["Strength"].default_value = 3.2
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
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
        ldata.spot_blend = 0.35
        ldata.shadow_soft_size = float(size)

    lobj = bpy.data.objects.new(name, ldata)
    lobj.location = Vector(location)
    if target is not None:
        direction = Vector(target) - Vector(location)
        if direction.length > 1e-5:
            lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return link_obj(lobj, collection)
