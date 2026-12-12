"""compat_bpy.py — Cross-version Blender 4.2 through 5.3+ compatibility & geometry helpers."""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix


def get_blender_version():
    return bpy.app.version


def set_smooth_shading(mesh_obj, smooth=True):
    """Safely enables smooth shading across Blender 4.1-5.3+ without deprecated use_auto_smooth."""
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
    """Configures crash-resilient PNG sequence output across all Blender versions."""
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
        rl.location = (-320, 0)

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
            out_node.location = (320, 0)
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


def add_camera_shake(cam_obj, start_frame, end_frame, strength=0.012, scale=6.0, phase=0.0):
    """Adds smooth handheld noise shake to camera rotation bounded to a shot frame range."""
    for axis in (0, 2):
        cam_obj.keyframe_insert(data_path="rotation_euler", index=axis, frame=int(start_frame))
    anim = cam_obj.animation_data
    if not anim or not anim.action:
        return
    for fc in iter_action_fcurves(anim.action):
        if fc.data_path == "rotation_euler" and fc.array_index in (0, 2):
            mod = fc.modifiers.new(type="NOISE")
            mod.scale = scale
            mod.strength = strength
            mod.phase = phase + fc.array_index * 13.7
            mod.use_restricted_range = True
            mod.frame_start = float(start_frame)
            mod.frame_end = float(end_frame)
            mod.blend_in = 2.0
            mod.blend_out = 2.0


def bind_camera_marker(scene, name, cam_obj, frame):
    """Binds a camera to a timeline marker for instantaneous hard cuts during render."""
    marker = scene.timeline_markers.new(name=name, frame=int(frame))
    marker.camera = cam_obj
    return marker


def set_visibility_window(obj, start_frame, end_frame):
    """Shows an object ONLY during [start_frame, end_frame] using CONSTANT interpolation."""
    for prop in ("hide_viewport", "hide_render"):
        setattr(obj, prop, True)
        obj.keyframe_insert(data_path=prop, frame=max(0, int(start_frame) - 1))
        setattr(obj, prop, False)
        obj.keyframe_insert(data_path=prop, frame=int(start_frame))
        setattr(obj, prop, True)
        obj.keyframe_insert(data_path=prop, frame=int(end_frame) + 1)
    set_interpolation(obj, "CONSTANT", data_path_filter="hide_")


def ensure_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, collection=None):
    target = collection if collection is not None else bpy.context.scene.collection
    if obj.name not in target.objects:
        target.objects.link(obj)
    return obj


def create_empty(name, location=(0, 0, 0), parent=None, collection=None):
    emp = bpy.data.objects.new(name, None)
    emp.location = Vector(location)
    if parent is not None:
        emp.parent = parent
    return link_obj(emp, collection)


def create_mesh_obj(name, bm, location=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1),
                    material=None, smooth=True, parent=None, collection=None):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    obj.rotation_euler = rotation
    obj.scale = scale
    if material is not None:
        obj.data.materials.append(material)
    if smooth:
        set_smooth_shading(obj, True)
    if parent is not None:
        obj.parent = parent
    return link_obj(obj, collection)


def make_box(name, size=(1, 1, 1), bevel=0.0, segments=2, **kwargs):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel,
            segments=segments,
            affect="EDGES",
            clamp_overlap=True,
        )
    return create_mesh_obj(name, bm, **kwargs)


def make_sphere(name, radius=0.5, u_segs=24, v_segs=16, scale_vec=(1, 1, 1), invert_normals=False, **kwargs):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=radius)
    if scale_vec != (1, 1, 1):
        bmesh.ops.scale(bm, vec=Vector(scale_vec), verts=bm.verts)
    if invert_normals:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return create_mesh_obj(name, bm, **kwargs)


def make_cylinder(name, radius1=0.2, radius2=0.2, depth=1.0, segments=24, cap_ends=True, bevel=0.0, **kwargs):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=cap_ends,
        cap_tris=False,
        segments=segments,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
    )
    if bevel > 0.0 and cap_ends:
        cap_edges = [e for e in bm.edges if len(e.link_faces) == 2 and any(abs(f.normal.z) > 0.8 for f in e.link_faces)]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    return create_mesh_obj(name, bm, **kwargs)


def make_capsule(name, radius_bottom=0.07, radius_top=0.08, length=0.4, segments=16, **kwargs):
    """Creates a smooth stylized tapered capsule centered along Z from -length/2 to +length/2."""
    bm = bmesh.new()
    cyl_len = max(0.02, length - (radius_bottom + radius_top) * 0.65)
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius_bottom,
        radius2=radius_top,
        depth=cyl_len,
    )
    bmesh.ops.create_uvsphere(
        bm, u_segments=segments, v_segments=10, radius=radius_top,
        matrix=Matrix.Translation((0, 0, cyl_len * 0.5)),
    )
    bmesh.ops.create_uvsphere(
        bm, u_segments=segments, v_segments=10, radius=radius_bottom,
        matrix=Matrix.Translation((0, 0, -cyl_len * 0.5)),
    )
    return create_mesh_obj(name, bm, **kwargs)


def make_ring_disc(name, inner_r=0.4, outer_r=0.5, thickness=0.015, segments=48, **kwargs):
    """Flat glowing ring for globe radar pulses or HUD accents."""
    bm = bmesh.new()
    top_in = []
    top_out = []
    bot_in = []
    bot_out = []
    hz = thickness * 0.5
    for i in range(segments):
        a = (2.0 * math.pi * i) / segments
        ca, sa = math.cos(a), math.sin(a)
        top_in.append(bm.verts.new((inner_r * ca, inner_r * sa, hz)))
        top_out.append(bm.verts.new((outer_r * ca, outer_r * sa, hz)))
        bot_in.append(bm.verts.new((inner_r * ca, inner_r * sa, -hz)))
        bot_out.append(bm.verts.new((outer_r * ca, outer_r * sa, -hz)))
    for i in range(segments):
        j = (i + 1) % segments
        bm.faces.new((top_in[i], top_out[i], top_out[j], top_in[j]))
        bm.faces.new((bot_out[i], bot_in[i], bot_in[j], bot_out[j]))
        bm.faces.new((top_out[i], bot_out[i], bot_out[j], top_out[j]))
        bm.faces.new((bot_in[i], top_in[i], top_in[j], bot_in[j]))
    return create_mesh_obj(name, bm, **kwargs)


def create_shot_camera(name, lens, pos_keys, target_keys, start_frame, end_frame,
                       shake_strength=0.0, shake_scale=6.0, impact_shake=None, collection=None):
    """
    Studio camera rig: CamRig Empty moves & tracks TargetEmpty; child Camera carries pure local shake.
    Guarantees zero gimbal lock and deterministic 9:16 vertical framing.
    """
    rig = create_empty(f"Rig_{name}", location=pos_keys[0][1], collection=collection)
    target = create_empty(f"Target_{name}", location=target_keys[0][1], collection=collection)

    for frame, pos in pos_keys:
        rig.location = Vector(pos)
        rig.keyframe_insert("location", frame=int(frame))
    set_interpolation(rig, "BEZIER")

    for frame, tpos in target_keys:
        target.location = Vector(tpos)
        target.keyframe_insert("location", frame=int(frame))
    set_interpolation(target, "BEZIER")

    trk = rig.constraints.new(type="TRACK_TO")
    trk.target = target
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"

    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = float(lens)
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 180.0

    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.parent = rig
    cam_obj.location = Vector((0.0, 0.0, 0.0))
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    link_obj(cam_obj, collection)

    if shake_strength > 0.0:
        add_camera_shake(cam_obj, start_frame, end_frame, strength=shake_strength, scale=shake_scale)

    if impact_shake is not None:
        imp_start, imp_end, imp_strength, imp_scale = impact_shake
        add_camera_shake(cam_obj, imp_start, imp_end, strength=imp_strength, scale=imp_scale, phase=42.0)

    return cam_obj, rig, target
