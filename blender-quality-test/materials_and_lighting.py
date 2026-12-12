"""materials_and_lighting.py — Upgraded EEVEE shaders: real Earth maps, crisp Amber X-ray, wispy smoke, wet concrete."""
from pathlib import Path
import bpy
from mathutils import Vector
from compat_bpy import set_bsdf_input, link_obj

TEX_DIR = Path(__file__).resolve().parent / "textures"
try:
    from textures_data import materialize as _materialize_textures
    _materialize_textures(TEX_DIR)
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
            set_bsdf_input(bsdf, ["Coat Roughness", "Clearcoat Roughness"], 0.12)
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


def make_fabric_mat(name, base_color, roughness=0.68):
    """Subtle micro-weave cloth shader for Hero hoodie & joggers (adds tactile realism under rim light)."""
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

    noise.inputs["Scale"].default_value = 180.0
    noise.inputs["Detail"].default_value = 4.0
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.003

    set_bsdf_input(bsdf, "Base Color", (*base_color[:3], 1.0))
    set_bsdf_input(bsdf, "Roughness", roughness)
    set_bsdf_input(bsdf, ["Sheen Weight", "Sheen"], 0.35)

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_xray_amber_mat(name="Mat_XRay_Amber_Glass", color=(1.0, 0.44, 0.04), strength=2.4):
    """
    Upgraded Crystal-Clear Amber Fresnel X-Ray Shader:
    Almost completely transparent in the center (0.025) so internal steel machinery pops razor-sharp,
    while edges, bevels, and ribs glow hot translucent amber-orange!
    """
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

    lw.inputs["Blend"].default_value = 0.22
    ramp.color_ramp.elements[0].position = 0.36
    ramp.color_ramp.elements[0].color = (0.025, 0.025, 0.025, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.68)
    e_mid.color = (0.28, 0.28, 0.28, 1.0)
    ramp.color_ramp.elements[1].position = 0.94
    ramp.color_ramp.elements[1].color = (0.95, 0.95, 0.95, 1.0)

    emit.inputs["Color"].default_value = (*color[:3], 1.0)
    emit.inputs["Strength"].default_value = float(strength)

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_earth_texture_mat(name="Mat_Earth_Real"):
    """Loads bundled 2048x1024 stylized Earth albedo, roughness & relief bump PNGs cleanly."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    img_albedo = _load_image("earth_albedo.png", "sRGB")
    img_rough = _load_image("earth_rough.png", "Non-Color")
    img_bump = _load_image("earth_bump.png", "Non-Color")

    if img_albedo is not None:
        tex_a = nt.nodes.new("ShaderNodeTexImage")
        tex_a.image = img_albedo
        nt.links.new(tc.outputs["UV"], tex_a.inputs["Vector"])
        nt.links.new(tex_a.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        set_bsdf_input(bsdf, "Base Color", (0.08, 0.28, 0.52, 1.0))

    if img_rough is not None:
        tex_r = nt.nodes.new("ShaderNodeTexImage")
        tex_r.image = img_rough
        nt.links.new(tc.outputs["UV"], tex_r.inputs["Vector"])
        nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        set_bsdf_input(bsdf, "Roughness", 0.45)

    if img_bump is not None:
        tex_b = nt.nodes.new("ShaderNodeTexImage")
        tex_b.image = img_bump
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.22
        bump.inputs["Distance"].default_value = 0.03
        nt.links.new(tc.outputs["UV"], tex_b.inputs["Vector"])
        nt.links.new(tex_b.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    set_bsdf_input(bsdf, ["Specular IOR Level", "Specular"], 0.60)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_atmosphere_halo_mat(name="Mat_Globe_Atmosphere", color=(0.24, 0.78, 1.0), strength=2.2):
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

    lw.inputs["Blend"].default_value = 0.22
    ramp.color_ramp.elements[0].position = 0.48
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.94
    ramp.color_ramp.elements[1].color = (0.78, 0.78, 0.78, 1.0)

    emit.inputs["Color"].default_value = (*color[:3], 1.0)
    emit.inputs["Strength"].default_value = float(strength)

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_starfield_mat(name="Mat_Starfield"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    ramp = nt.nodes.new("ShaderNodeValToRGB")

    vor.inputs["Scale"].default_value = 110.0
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.85, 0.92, 1.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.065
    ramp.color_ramp.elements[1].color = (0.002, 0.004, 0.009, 1.0)

    emit.inputs["Strength"].default_value = 1.15
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_phone_ui_mat(name="Mat_Phone_Screen_UI"):
    """Loads crisp textures/phone_screen.png at controlled emission so UI stays readable without blowing out."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    img = _load_image("phone_screen.png", "sRGB")
    if img is not None:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    else:
        emit.inputs["Color"].default_value = (0.35, 0.65, 1.0, 1.0)

    emit.inputs["Strength"].default_value = 1.25
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_concrete_mat(name="Mat_Concrete", tint=(0.15, 0.16, 0.18), wet_puddles=False):
    """Multi-scale weathered concrete shader with optional glossy wet floor puddles."""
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
    n_macro.inputs["Roughness"].default_value = 0.68

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.22
    ramp_c.color_ramp.elements[0].color = (tint[0] * 0.55, tint[1] * 0.55, tint[2] * 0.55, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.78
    ramp_c.color_ramp.elements[1].color = (tint[0] * 1.35, tint[1] * 1.35, tint[2] * 1.35, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.025

    nt.links.new(tc.outputs["Object"], n_macro.inputs["Vector"])
    nt.links.new(n_macro.outputs["Fac"], ramp_c.inputs["Fac"])
    nt.links.new(n_macro.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(ramp_c.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if wet_puddles:
        n_wet = nt.nodes.new("ShaderNodeTexNoise")
        n_wet.inputs["Scale"].default_value = 0.85
        n_wet.inputs["Detail"].default_value = 5.0
        ramp_r = nt.nodes.new("ShaderNodeValToRGB")
        ramp_r.color_ramp.elements[0].position = 0.42
        ramp_r.color_ramp.elements[0].color = (0.09, 0.09, 0.09, 1.0)  # Wet mirror puddle
        ramp_r.color_ramp.elements[1].position = 0.58
        ramp_r.color_ramp.elements[1].color = (0.78, 0.78, 0.78, 1.0)  # Dry concrete
        nt.links.new(tc.outputs["Object"], n_wet.inputs["Vector"])
        nt.links.new(n_wet.outputs["Fac"], ramp_r.inputs["Fac"])
        nt.links.new(ramp_r.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        set_bsdf_input(bsdf, "Roughness", 0.78)

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_smoke_card_mat(name="Mat_Wispy_Smoke", opacity=0.32, seed_offset=0.0):
    """
    Soft billowing radial-gradient x noise dust shader for camera-facing smoke cards.
    Alpha fades smoothly to 0.0 well inside the quad edges -> ZERO hard sphere edges!
    """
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
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    set_bsdf_input(bsdf, "Base Color", (0.45, 0.34, 0.32, 1.0))
    set_bsdf_input(bsdf, "Roughness", 0.95)
    set_bsdf_input(bsdf, ["Specular IOR Level", "Specular"], 0.05)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Location"].default_value = (-1.0, -1.0, 0.0)
    mapping.inputs["Scale"].default_value = (2.0, 2.0, 1.0)

    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "QUADRATIC_SPHERE"

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    noise_map = nt.nodes.new("ShaderNodeMapping")
    noise_map.inputs["Location"].default_value = (seed_offset, seed_offset * 1.7, 0.0)

    ramp_n = nt.nodes.new("ShaderNodeValToRGB")
    ramp_n.color_ramp.elements[0].position = 0.30
    ramp_n.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_n.color_ramp.elements[1].position = 0.78
    ramp_n.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = "MULTIPLY"
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.inputs[1].default_value = float(opacity)

    nt.links.new(tc.outputs["UV"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], noise_map.inputs["Vector"])
    nt.links.new(noise_map.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp_n.inputs["Fac"])
    nt.links.new(grad.outputs["Fac"], mul1.inputs[0])
    nt.links.new(ramp_n.outputs["Color"], mul1.inputs[1])
    nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
    nt.links.new(mul2.outputs["Value"], bsdf.inputs["Alpha"])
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
