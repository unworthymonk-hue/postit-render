import bpy


def configure_eevee_and_compositor(
    scene,
    width=1080,
    height=1920,
    fps=30,
    frame_start=1,
    frame_end=300,
    samples=48,
):
    """Configure EEVEE (3.6 through 4.5+ safe), AgX/Filmic grading, and Compositor FOG_GLOW bloom."""
    # Auto-detect Blender 4.2+ EEVEE Next vs Blender 3.6-4.1 EEVEE
    engine_prop = bpy.types.RenderSettings.bl_rna.properties["engine"]
    available_engines = {item.identifier for item in engine_prop.enum_items}
    if "BLENDER_EEVEE_NEXT" in available_engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    else:
        scene.render.engine = "BLENDER_EEVEE"

    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = frame_start
    scene.frame_end = frame_end

    # EEVEE quality settings (guarded per Blender version)
    eevee = scene.eevee
    if hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = samples
    if hasattr(eevee, "use_bloom"):
        eevee.use_bloom = True
        eevee.bloom_threshold = 0.85
        eevee.bloom_intensity = 0.08
        eevee.bloom_radius = 6.5
    if hasattr(eevee, "use_gtao"):
        eevee.use_gtao = True
    if hasattr(eevee, "use_ssr"):
        eevee.use_ssr = True
        if hasattr(eevee, "use_ssr_refraction"):
            eevee.use_ssr_refraction = True
    if hasattr(eevee, "use_raytracing"):
        eevee.use_raytracing = True
    if hasattr(eevee, "use_shadows"):
        eevee.use_shadows = True
    if hasattr(eevee, "volumetric_tile_size"):
        eevee.volumetric_tile_size = "4"
    if hasattr(eevee, "volumetric_samples"):
        eevee.volumetric_samples = 64
    if hasattr(eevee, "use_volumetric_shadows"):
        eevee.use_volumetric_shadows = True

    # Cinema Color Management (AgX preferred, Filmic fallback)
    try:
        scene.view_settings.view_transform = "AgX"
        try:
            scene.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            scene.view_settings.look = "None"
    except Exception:
        scene.view_settings.view_transform = "Filmic"
        try:
            scene.view_settings.look = "Medium High Contrast"
        except Exception:
            pass
    scene.view_settings.exposure = 0.15

    # Video output defaults (H.264 high-bitrate studio master)
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    scene.render.ffmpeg.audio_codec = "AAC"
    scene.render.ffmpeg.audio_bitrate = 320

    # Compositor Optical Bloom (Glare FOG_GLOW) + Subtle Vignette
    # Works reliably on Blender 3.6 through 4.5+
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()

    n_rl = tree.nodes.new("CompositorNodeRLayers")
    n_rl.location = (-400, 0)

    n_glare = tree.nodes.new("CompositorNodeGlare")
    n_glare.location = (-100, 0)
    n_glare.glare_type = "FOG_GLOW"
    n_glare.quality = "HIGH"
    n_glare.threshold = 0.90
    n_glare.size = 7
    if hasattr(n_glare, "mix"):
        n_glare.mix = -0.25

    n_cb = tree.nodes.new("CompositorNodeColorBalance")
    n_cb.location = (180, 0)
    n_cb.correction_method = "LIFT_GAMMA_GAIN"
    n_cb.lift = (0.985, 0.99, 1.015)   # Subtle cool cinema shadow lift
    n_cb.gamma = (1.0, 1.0, 1.0)
    n_cb.gain = (1.03, 1.01, 0.98)     # Subtle warm highlight richness

    n_comp = tree.nodes.new("CompositorNodeComposite")
    n_comp.location = (460, 0)

    tree.links.new(n_rl.outputs["Image"], n_glare.inputs["Image"])
    tree.links.new(n_glare.outputs["Image"], n_cb.inputs["Image"])
    tree.links.new(n_cb.outputs["Image"], n_comp.inputs["Image"])


def setup_world_ambient(scene, color=(0.018, 0.032, 0.068), strength=0.14):
    """Low moody ambient world so practical lamps, windows & neon dominate contrast."""
    if not scene.world:
        scene.world = bpy.data.worlds.new("ToonCraftWorld")
    world = scene.world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def create_volumetric_mist_box(
    name,
    location=(0, 0, 2.5),
    scale=(12.0, 14.0, 5.0),
    density=0.022,
    anisotropy=0.62,
    color=(0.76, 0.86, 1.0),
    collection=None,
):
    """Bounded Principled Volume box for soft, realistic EEVEE volumetric light shafts."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    box = bpy.context.active_object
    box.name = name
    box.scale = scale
    box.display_type = "WIRE"

    mat = bpy.data.materials.new(name=f"{name}_VolMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Density"].default_value = density
    vol.inputs["Anisotropy"].default_value = anisotropy

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    box.data.materials.append(mat)

    if collection and box.name not in collection.objects:
        for col in list(box.users_collection):
            col.objects.unlink(box)
        collection.objects.link(box)
    return box


def add_cinema_light(
    name,
    light_type="SPOT",
    location=(0, 0, 3),
    rotation=(0, 0, 0),
    color=(1.0, 0.72, 0.42),
    energy=450.0,
    spot_size_deg=55.0,
    spot_blend=0.55,
    shadow_soft_size=0.25,
    collection=None,
):
    """Create a calibrated EEVEE light (SPOT / POINT / AREA / SUN)."""
    import math
    ldata = bpy.data.lights.new(name=name, type=light_type)
    ldata.color = color
    ldata.energy = energy
    if hasattr(ldata, "shadow_soft_size"):
        ldata.shadow_soft_size = shadow_soft_size
    if hasattr(ldata, "use_shadow"):
        ldata.use_shadow = True
    if light_type == "SPOT":
        ldata.spot_size = math.radians(spot_size_deg)
        ldata.spot_blend = spot_blend
    elif light_type == "AREA":
        ldata.size = max(0.4, shadow_soft_size * 2.0)

    obj = bpy.data.objects.new(name=name, object_data=ldata)
    obj.location = location
    obj.rotation_euler = rotation
    target_col = collection if collection else bpy.context.scene.collection
    target_col.objects.link(obj)
    return obj


def make_soft_toon_material(
    name,
    color=(0.5, 0.5, 0.5),
    roughness=0.72,
    metallic=0.0,
    rim_color=None,
    rim_strength=0.14,
):
    """Hybrid Soft-3D + Fresnel Rim material that responds smoothly to real EEVEE lamps."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    elif "Specular" in bsdf.inputs:
        bsdf.inputs["Specular"].default_value = 0.25

    out = nt.nodes.new("ShaderNodeOutputMaterial")

    if rim_color and rim_strength > 0.0:
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.55
        ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        ramp.color_ramp.elements[1].position = 0.92
        ramp.color_ramp.elements[1].color = (*rim_color, 1.0)
        nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])

        emit = nt.nodes.new("ShaderNodeEmission")
        emit.inputs["Strength"].default_value = rim_strength
        nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])

        add_sh = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(bsdf.outputs["BSDF"], add_sh.inputs[0])
        nt.links.new(emit.outputs["Emission"], add_sh.inputs[1])
        nt.links.new(add_sh.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_emissive_material(name, color=(1.0, 0.78, 0.45), strength=10.0):
    """Emissive material driving real Compositor FOG_GLOW bloom."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*color, 1.0)
    emit.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def get_or_create_outline_material(color=(0.012, 0.008, 0.022)):
    """Backface-culled chromatic obsidian ink material for inverted-hull 2D-in-3D outlines."""
    mat_name = "ToonCraft_InkOutline"
    if mat_name in bpy.data.materials:
        return bpy.data.materials[mat_name]
    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    if hasattr(mat, "shadow_method"):
        mat.shadow_method = "NONE"
    nt = mat.node_tree
    nt.nodes.clear()
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*color, 1.0)
    emit.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def add_toon_outline(obj, thickness=0.014):
    """Apply crisp inverted-hull ink outline to any 3D mesh via Solidify modifier."""
    if obj.type != "MESH":
        return
    outline_mat = get_or_create_outline_material()
    if len(obj.data.materials) == 0:
        obj.data.materials.append(make_soft_toon_material(f"{obj.name}_DefaultMat"))
    if outline_mat.name not in [m.name for m in obj.data.materials if m]:
        obj.data.materials.append(outline_mat)
    mat_idx = [m.name for m in obj.data.materials if m].index(outline_mat.name)

    mod = obj.modifiers.new(name="ToonOutline", type="SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = mat_idx
