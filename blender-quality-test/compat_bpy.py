"""compat_bpy.py — Cross-version compatibility layer for Blender 4.2 through 5.3+."""
import bpy


def get_blender_version():
    return bpy.app.version


def set_smooth_shading(mesh_obj, smooth=True):
    """Safely enables smooth shading across Blender 4.1–5.3+ without deprecated use_auto_smooth."""
    mesh = getattr(mesh_obj, "data", None)
    if mesh is None or not hasattr(mesh, "polygons") or len(mesh.polygons) == 0:
        return
    mesh.polygons.foreach_set("use_smooth", [bool(smooth)] * len(mesh.polygons))
    mesh.update()


def configure_eevee(scene, samples=32, width=1080, height=1920, fps=30, use_motion_blur=True):
    """Configures EEVEE safely across Blender 4.2-4.5 (BLENDER_EEVEE_NEXT) and 5.0-5.3+ (BLENDER_EEVEE)."""
    available_engines = {
        item.identifier
        for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    }
    if "BLENDER_EEVEE" in available_engines:
        scene.render.engine = "BLENDER_EEVEE"
    elif "BLENDER_EEVEE_NEXT" in available_engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    else:
        scene.render.engine = "CYCLES"

    scene.render.resolution_x = int(width)
    scene.render.resolution_y = int(height)
    scene.render.resolution_percentage = 100
    scene.render.fps = int(fps)
    scene.render.fps_base = 1.0

    if hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = int(samples)
        if hasattr(scene.eevee, "use_raytracing"):
            scene.eevee.use_raytracing = True
        if hasattr(scene.eevee, "use_shadows"):
            scene.eevee.use_shadows = True

    if hasattr(scene.render, "use_motion_blur"):
        scene.render.use_motion_blur = bool(use_motion_blur)
        if hasattr(scene.render, "motion_blur_shutter"):
            scene.render.motion_blur_shutter = 0.35

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        try:
            scene.view_settings.view_transform = "Filmic"
            scene.view_settings.look = "High Contrast"
        except Exception:
            pass
    scene.view_settings.exposure = 0.0


def set_bsdf_input(bsdf, candidate_names, value):
    """Safely sets a Principled BSDF input across Blender 3.x / 4.x / 5.x socket renames."""
    if isinstance(candidate_names, str):
        candidate_names = [candidate_names]
    for name in candidate_names:
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = value
            return bsdf.inputs[name]
    return None


def configure_output_png(scene, output_prefix):
    """Configures safe PNG sequence output (crash-resilient across all Blender versions)."""
    scene.render.filepath = output_prefix
    img = scene.render.image_settings
    if hasattr(img, "media_type"):
        try:
            img.media_type = "IMAGE"
        except Exception:
            pass
    img.file_format = "PNG"
    img.color_mode = "RGB"
    img.compression = 15


def configure_output_mp4(scene, output_filepath):
    """Configures direct MP4 output safely for Blender 4.x and 5.0-5.3+ (handles media_type gating)."""
    scene.render.filepath = output_filepath
    img = scene.render.image_settings
    if hasattr(img, "media_type"):
        try:
            img.media_type = "VIDEO"
        except Exception:
            pass
    try:
        img.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.ffmpeg.ffmpeg_preset = "GOOD"
        return True
    except Exception:
        configure_output_png(scene, output_filepath.replace(".mp4", "_"))
        return False


def setup_compositor_bloom(scene, threshold=1.0, size=7, mix=0.0):
    """Replaces legacy eevee.use_bloom with Compositor Fog Glow safely in Blender 4.2-5.3+."""
    try:
        if hasattr(scene, "use_nodes"):
            scene.use_nodes = True
        tree = getattr(scene, "node_tree", None)
        if tree is None and hasattr(scene, "compositing_node_group"):
            if scene.compositing_node_group is None:
                tree = bpy.data.node_groups.new("StudioCompositor", "CompositorNodeTree")
                scene.compositing_node_group = tree
            else:
                tree = scene.compositing_node_group
        if tree is None:
            return

        nodes = tree.nodes
        links = tree.links
        nodes.clear()

        rl = nodes.new("CompositorNodeRLayers")
        rl.location = (-300, 0)

        glare = nodes.new("CompositorNodeGlare")
        glare.location = (0, 0)
        glare.glare_type = "FOG_GLOW"
        if hasattr(glare, "quality"):
            glare.quality = "HIGH"
        if hasattr(glare, "threshold"):
            glare.threshold = threshold
        elif "Threshold" in glare.inputs:
            glare.inputs["Threshold"].default_value = threshold
        if hasattr(glare, "size"):
            glare.size = size
        elif "Size" in glare.inputs:
            glare.inputs["Size"].default_value = size
        if hasattr(glare, "mix"):
            glare.mix = mix

        out_node = None
        for node_type in ("CompositorNodeComposite", "NodeGroupOutput"):
            try:
                out_node = nodes.new(node_type)
                break
            except Exception:
                continue

        if out_node is not None:
            out_node.location = (300, 0)
            links.new(rl.outputs["Image"], glare.inputs["Image"])
            if len(out_node.inputs) == 0 and hasattr(tree, "interface"):
                tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            if len(out_node.inputs) > 0:
                links.new(glare.outputs["Image"], out_node.inputs[0])
    except Exception as exc:
        print(f"[compat_bpy] Compositor bloom skipped gracefully: {exc}")


def iter_action_fcurves(action):
    """Yields all F-Curves in an Action across both Blender 4.x (legacy) and 5.x (layered/slotted)."""
    if action is None:
        return
    if hasattr(action, "layers") and len(action.layers) > 0:
        for layer in action.layers:
            for strip in getattr(layer, "strips", []):
                for cbag in getattr(strip, "channelbags", []):
                    for fc in getattr(cbag, "fcurves", []):
                        yield fc
    elif hasattr(action, "fcurves"):
        for fc in action.fcurves:
            yield fc


def set_interpolation(obj, interp="BEZIER", data_path_filter=None):
    """Sets keyframe interpolation safely across Blender 4.x and 5.x."""
    anim = getattr(obj, "animation_data", None)
    if not anim or not anim.action:
        return
    for fc in iter_action_fcurves(anim.action):
        if data_path_filter and data_path_filter not in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def add_camera_shake(cam_obj, start_frame, end_frame, strength=0.012, scale=6.0):
    """Adds smooth handheld noise shake to camera rotation bounded to a shot frame range."""
    for axis in (0, 2):
        cam_obj.keyframe_insert(data_path="rotation_euler", index=axis, frame=start_frame)
    anim = cam_obj.animation_data
    if not anim or not anim.action:
        return
    for fc in iter_action_fcurves(anim.action):
        if fc.data_path == "rotation_euler" and fc.array_index in (0, 2):
            mod = fc.modifiers.new(type="NOISE")
            mod.scale = scale
            mod.strength = strength
            mod.use_restricted_range = True
            mod.frame_start = start_frame
            mod.frame_end = end_frame
            mod.blend_in = 2
            mod.blend_out = 2


def bind_camera_marker(scene, name, cam_obj, frame):
    """Binds a camera to a timeline marker for instantaneous hard cuts during render."""
    marker = scene.timeline_markers.new(name=name, frame=int(frame))
    marker.camera = cam_obj
    return marker


def set_visibility_window(obj, start_frame, end_frame):
    """Shows an object ONLY during [start_frame, end_frame] using CONSTANT interpolation."""
    for prop in ("hide_viewport", "hide_render"):
        setattr(obj, prop, True)
        obj.keyframe_insert(data_path=prop, frame=max(0, start_frame - 1))
        setattr(obj, prop, False)
        obj.keyframe_insert(data_path=prop, frame=start_frame)
        setattr(obj, prop, True)
        obj.keyframe_insert(data_path=prop, frame=end_frame + 1)
    set_interpolation(obj, "CONSTANT", data_path_filter="hide_")
