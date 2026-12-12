"""compat_bpy.py — Blender 4.2-5.3+ compatibility, organic lofting, 2-bone IK, UV globe & studio rigs."""
import math
import random
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix


def get_blender_version():
    return bpy.app.version


def set_smooth_shading(mesh_obj, smooth=True):
    """Safely sets polygon shading across Blender 4.1-5.3+ without removed use_auto_smooth."""
    mesh = getattr(mesh_obj, "data", None)
    if mesh is None or not hasattr(mesh, "polygons") or len(mesh.polygons) == 0:
        return
    mesh.polygons.foreach_set("use_smooth", [bool(smooth)] * len(mesh.polygons))
    mesh.update()


def disable_shadow(obj):
    """Prevents HUD, captions, smoke cards & floating readouts from casting shadows."""
    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False


def add_subsurf(obj, levels=2, render_levels=2):
    mod = obj.modifiers.new(name="Subsurf", type="SUBSURF")
    mod.levels = int(levels)
    mod.render_levels = int(render_levels)
    return mod


def load_bold_font():
    """Finds a crisp heavy sans-serif font on Windows/macOS/Linux for authentic Shorts typography."""
    candidates = [
        # Windows
        r"C:\Windows\Fonts\ariblk.ttf",
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return bpy.data.fonts.load(path, check_existing=True)
            except Exception:
                continue
    return None


def configure_eevee(scene, samples=32, width=1080, height=1920, fps=30, use_motion_blur=True):
    """Configures EEVEE cleanly across Blender 4.2-4.5 (BLENDER_EEVEE_NEXT) and 5.0-5.3+ (BLENDER_EEVEE)."""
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
        if hasattr(scene.eevee, "shadow_ray_count"):
            scene.eevee.shadow_ray_count = 2
        if hasattr(scene.eevee, "shadow_step_count"):
            scene.eevee.shadow_step_count = 8

    if hasattr(scene.render, "use_motion_blur"):
        scene.render.use_motion_blur = bool(use_motion_blur)
        if hasattr(scene.render, "motion_blur_shutter"):
            scene.render.motion_blur_shutter = 0.30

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
    if isinstance(candidate_names, str):
        candidate_names = [candidate_names]
    for name in candidate_names:
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = value
            return bsdf.inputs[name]
    return None


def configure_output_png(scene, output_prefix):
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


def setup_compositor_bloom(scene, threshold=1.30, size=6, mix=-0.35):
    """Tight cinematic Fog Glow bloom (threshold > 1.25 so crisp white captions NEVER blur!)."""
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
        elif "Mix" in glare.inputs:
            glare.inputs["Mix"].default_value = mix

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
    anim = getattr(obj, "animation_data", None)
    if not anim or not anim.action:
        return
    for fc in iter_action_fcurves(anim.action):
        if data_path_filter and data_path_filter not in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def add_camera_shake(cam_obj, start_frame, end_frame, strength=0.010, scale=6.0, phase=0.0):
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
    marker = scene.timeline_markers.new(name=name, frame=int(frame))
    marker.camera = cam_obj
    return marker


def set_visibility_window(obj, start_frame, end_frame):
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
                    material=None, smooth=True, parent=None, collection=None, subsurf=0):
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
    if subsurf > 0:
        add_subsurf(obj, levels=subsurf, render_levels=subsurf)
    if parent is not None:
        obj.parent = parent
    return link_obj(obj, collection)


def make_lofted_mesh(name, rings, cap_start=True, cap_end=True, **kwargs):
    """
    Creates a single continuous seamless quad-topology organic mesh from cross-section rings.
    Each ring is a list of N (x, y, z) tuples with identical length N >= 3.
    """
    bm = bmesh.new()
    n = len(rings[0])
    vert_rings = []
    for ring in rings:
        vert_rings.append([bm.verts.new(Vector(p)) for p in ring])

    for r_i in range(len(vert_rings) - 1):
        r0 = vert_rings[r_i]
        r1 = vert_rings[r_i + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    if cap_start:
        c0 = sum((v.co for v in vert_rings[0]), Vector()) / n
        cv0 = bm.verts.new(c0)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((vert_rings[0][j], vert_rings[0][i], cv0))
    if cap_end:
        c1 = sum((v.co for v in vert_rings[-1]), Vector()) / n
        cv1 = bm.verts.new(c1)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((vert_rings[-1][i], vert_rings[-1][j], cv1))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_obj(name, bm, **kwargs)


def make_tube_along_points(name, points, radii, segments=14, cap_ends=True, **kwargs):
    """Creates a smooth organic tapered lofted limb/pipe along an arbitrary 3D polyline."""
    rings = []
    up_ref = Vector((0, 1, 0))
    for idx, pt in enumerate(points):
        p = Vector(pt)
        if idx == 0:
            tangent = (Vector(points[1]) - p).normalized()
        elif idx == len(points) - 1:
            tangent = (p - Vector(points[-2])).normalized()
        else:
            tangent = (Vector(points[idx + 1]) - Vector(points[idx - 1])).normalized()
        if tangent.length < 1e-6:
            tangent = Vector((0, 0, 1))

        ref = up_ref if abs(tangent.dot(up_ref)) < 0.92 else Vector((1, 0, 0))
        side_a = tangent.cross(ref).normalized()
        side_b = tangent.cross(side_a).normalized()

        rx, ry = radii[idx] if isinstance(radii[idx], (tuple, list)) else (radii[idx], radii[idx])
        ring = []
        for s in range(segments):
            ang = (2.0 * math.pi * s) / segments
            offset = side_a * (math.cos(ang) * rx) + side_b * (math.sin(ang) * ry)
            ring.append(p + offset)
        rings.append(ring)
    return make_lofted_mesh(name, rings, cap_start=cap_ends, cap_end=cap_ends, **kwargs)


def solve_two_bone_ik(p_start, p_target, len1, len2, pole_hint):
    """Exact 3D Law-of-Cosines 2-bone IK returning (elbow_pos, wrist_pos)."""
    a = Vector(p_start)
    t = Vector(p_target)
    diff = t - a
    dist = diff.length
    max_reach = (len1 + len2) * 0.992
    min_reach = abs(len1 - len2) + 0.01
    clamped = max(min_reach, min(max_reach, dist))
    dir_vec = diff.normalized() if dist > 1e-6 else Vector((0, -1, 0))
    wrist = a + dir_vec * clamped

    cos_angle = (len1 * len1 + clamped * clamped - len2 * len2) / (2.0 * len1 * clamped)
    cos_angle = max(-1.0, min(1.0, cos_angle))
    sin_angle = math.sqrt(max(0.0, 1.0 - cos_angle * cos_angle))

    pole_vec = Vector(pole_hint) - a
    pole_perp = pole_vec - dir_vec * pole_vec.dot(dir_vec)
    if pole_perp.length < 1e-6:
        pole_perp = Vector((0, 0, -1)).cross(dir_vec)
    pole_perp.normalize()

    elbow = a + dir_vec * (len1 * cos_angle) + pole_perp * (len1 * sin_angle)
    return elbow, wrist


def make_box(name, size=(1, 1, 1), bevel=0.0, segments=2, **kwargs):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm, geom=list(bm.edges), offset=bevel, segments=segments,
            affect="EDGES", clamp_overlap=True,
        )
    return create_mesh_obj(name, bm, **kwargs)


def make_sphere(name, radius=0.5, u_segs=28, v_segs=18, scale_vec=(1, 1, 1), invert_normals=False, **kwargs):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=radius)
    if scale_vec != (1, 1, 1):
        bmesh.ops.scale(bm, vec=Vector(scale_vec), verts=bm.verts)
    if invert_normals:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return create_mesh_obj(name, bm, **kwargs)


def make_uv_earth_sphere(name, radius=2.0, lon_segs=96, lat_segs=48, **kwargs):
    """
    Seam-free equirectangular UV Earth sphere:
    - lon=0 deg (Europe/Africa) faces -Y (straight at camera)
    - lon=-90 deg (Americas) faces -X (left)
    - lon=+90 deg (Asia/India) faces +X (right)
    - Exact match to latlon_to_vec() and standard equirectangular Earth PNGs!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    grid = []
    for j in range(lat_segs + 1):
        v = j / lat_segs
        lat = -math.pi * 0.5 + v * math.pi  # -90 deg (south) to +90 deg (north)
        row = []
        for i in range(lon_segs + 1):
            u = i / lon_segs
            lon = -math.pi + u * 2.0 * math.pi  # -180 deg to +180 deg
            x = radius * math.cos(lat) * math.sin(lon)
            y = -radius * math.cos(lat) * math.cos(lon)
            z = radius * math.sin(lat)
            row.append((bm.verts.new((x, y, z)), u, v))
        grid.append(row)

    for j in range(lat_segs):
        for i in range(lon_segs):
            v00, u00, w00 = grid[j][i]
            v10, u10, w10 = grid[j][i + 1]
            v11, u11, w11 = grid[j + 1][i + 1]
            v01, u01, w01 = grid[j + 1][i]
            try:
                face = bm.faces.new((v00, v10, v11, v01))
                uvs = [(u00, w00), (u10, w10), (u11, w11), (u01, w01)]
                for loop, uv in zip(face.loops, uvs):
                    loop[uv_layer].uv = uv
            except ValueError:
                pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_obj(name, bm, **kwargs)


def make_cylinder(name, radius1=0.2, radius2=0.2, depth=1.0, segments=28, cap_ends=True, bevel=0.0, **kwargs):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=cap_ends, cap_tris=False, segments=segments,
        radius1=radius1, radius2=radius2, depth=depth,
    )
    if bevel > 0.0 and cap_ends:
        cap_edges = [e for e in bm.edges if len(e.link_faces) == 2 and any(abs(f.normal.z) > 0.8 for f in e.link_faces)]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    return create_mesh_obj(name, bm, **kwargs)


def make_ring_disc(name, inner_r=0.4, outer_r=0.5, thickness=0.015, segments=48, **kwargs):
    bm = bmesh.new()
    top_in, top_out, bot_in, bot_out = [], [], [], []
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


def make_jagged_rock(name, size_vec=(0.25, 0.16, 0.22), seed=1, **kwargs):
    """Creates genuinely asymmetric fractured concrete shard with sharp flat cleavage planes."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5)
    # Apply asymmetric fracture slicing + angular displacement
    sx, sy, sz = size_vec
    cut_normals = [Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized() for _ in range(3)]
    for v in bm.verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        # Sharp fracture facets
        for n in cut_normals:
            proj = p.dot(n)
            if proj > 0.18 * max(sx, sy, sz):
                p -= n * (proj - 0.18 * max(sx, sy, sz)) * 0.65
        jitter = rng.uniform(0.74, 1.24)
        v.co = p * jitter
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh_obj(name, bm, smooth=False, **kwargs)


def make_quad_uv(name, width=1.0, height=1.0, **kwargs):
    """Clean 1-face quad in XY plane with exact [0..1] UVs (for smoke cards, phone display, decals)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hw, hh = width * 0.5, height * 0.5
    v0 = bm.verts.new((-hw, -hh, 0.0))
    v1 = bm.verts.new((hw, -hh, 0.0))
    v2 = bm.verts.new((hw, hh, 0.0))
    v3 = bm.verts.new((-hw, hh, 0.0))
    f = bm.faces.new((v0, v1, v2, v3))
    for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop[uv_layer].uv = uv
    return create_mesh_obj(name, bm, smooth=False, **kwargs)


def create_shot_camera(name, lens, pos_keys, target_keys, start_frame, end_frame,
                       shake_strength=0.0, shake_scale=6.0, impact_shake=None,
                       dof_focus_dist=None, dof_fstop=2.8, collection=None):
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
    cam_data.clip_end = 200.0
    if dof_focus_dist is not None:
        cam_data.dof.use_dof = True
        cam_data.dof.focus_distance = float(dof_focus_dist)
        cam_data.dof.aperture_fstop = float(dof_fstop)

    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.parent = rig
    cam_obj.location = Vector((0.0, 0.0, 0.0))
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    link_obj(cam_obj, collection)

    if shake_strength > 0.0:
        add_camera_shake(cam_obj, start_frame, end_frame, strength=shake_strength, scale=shake_scale)
    if impact_shake is not None:
        imp_s, imp_e, imp_str, imp_scl = impact_shake
        add_camera_shake(cam_obj, imp_s, imp_e, strength=imp_str, scale=imp_scl, phase=42.0)

    return cam_obj, rig, target
