"""environments_and_vfx.py — mesh primitives, camera helpers, set builders and VFX.

Every set lives on its own X offset (0 / 120 / 240 / 360 m) and is enclosed
(room box, star shell, black shell, tunnel) so lighting never bleeds between shots.
"""
import math
import random

import bpy
import bmesh
from mathutils import Vector

import materials_and_lighting as ML
from compat_bpy import set_smooth_shading, iter_action_fcurves, set_interpolation


# ====================================================================
# Mesh primitives (bmesh based: exact dimensions, scale stays 1.0)
# ====================================================================
def _finish_mesh(name, bm, mat, loc, rot, parent, smooth, scale=(1.0, 1.0, 1.0)):
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    ML.link_object(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    obj.location = loc
    obj.rotation_euler = rot
    obj.scale = scale
    if parent is not None:
        obj.parent = parent
    if smooth:
        set_smooth_shading(obj, True)
    return obj


def _add_mods(obj, bevel=0.0, subsurf=0):
    if bevel > 0:
        m = obj.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
    if subsurf > 0:
        m = obj.modifiers.new("Subsurf", "SUBSURF")
        m.levels = subsurf
        m.render_levels = subsurf


def prim_box(name, size, loc, mat, parent=None, rot=(0.0, 0.0, 0.0), bevel=0.0, subsurf=0, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    obj = _finish_mesh(name, bm, mat, loc, rot, parent, smooth)
    _add_mods(obj, bevel, subsurf)
    return obj


def prim_sphere(name, radius, loc, mat, parent=None, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0),
                u=24, v=16, smooth=True, flip=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=radius)
    if tuple(scale) != (1.0, 1.0, 1.0):
        bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    if flip:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return _finish_mesh(name, bm, mat, loc, rot, parent, smooth)


def prim_cone(name, r_bottom, r_top, depth, loc, mat, parent=None, rot=(0.0, 0.0, 0.0), seg=20, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r_bottom, radius2=r_top, depth=depth)
    return _finish_mesh(name, bm, mat, loc, rot, parent, smooth)


def prim_cylinder(name, radius, depth, loc, mat, parent=None, rot=(0.0, 0.0, 0.0), seg=32, smooth=True):
    return prim_cone(name, radius, radius, depth, loc, mat, parent, rot, seg, smooth)


def prim_torus(name, major, minor, loc, mat, parent=None, rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0),
               major_seg=40, minor_seg=12, smooth=True):
    bm = bmesh.new()
    rings = []
    for i in range(major_seg):
        u = 2.0 * math.pi * i / major_seg
        ring = []
        for j in range(minor_seg):
            v = 2.0 * math.pi * j / minor_seg
            rr = major + minor * math.cos(v)
            ring.append(bm.verts.new((rr * math.cos(u), rr * math.sin(u), minor * math.sin(v))))
        rings.append(ring)
    for i in range(major_seg):
        i2 = (i + 1) % major_seg
        for j in range(minor_seg):
            j2 = (j + 1) % minor_seg
            bm.faces.new((rings[i][j], rings[i2][j], rings[i2][j2], rings[i][j2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish_mesh(name, bm, mat, loc, rot, parent, smooth, scale)


def prim_extrude_poly(name, pts, thickness, loc, mat, parent=None, rot=(0.0, 0.0, 0.0), smooth=False):
    """Extrudes a counter-clockwise 2D outline along Z (used for pills and gears)."""
    bm = bmesh.new()
    h = thickness / 2.0
    top = [bm.verts.new((x, y, h)) for x, y in pts]
    bot = [bm.verts.new((x, y, -h)) for x, y in pts]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish_mesh(name, bm, mat, loc, rot, parent, smooth)


def pill_outline(w, h, segs=12):
    r = h / 2.0
    cx = max(w / 2.0 - r, 0.0)
    pts = []
    for i in range(segs + 1):
        a = -math.pi / 2 + math.pi * i / segs
        pts.append((cx + r * math.cos(a), r * math.sin(a)))
    for i in range(segs + 1):
        a = math.pi / 2 + math.pi * i / segs
        pts.append((-cx + r * math.cos(a), r * math.sin(a)))
    return pts


def gear_outline(teeth, r_root, r_out):
    pts = []
    step = 2.0 * math.pi / teeth
    for i in range(teeth):
        a0 = i * step
        for frac, rad in ((0.0, r_root), (0.12, r_out), (0.42, r_out), (0.54, r_root)):
            a = a0 + frac * step
            pts.append((rad * math.cos(a), rad * math.sin(a)))
    return pts


def prim_chunk(name, size, loc, mat, rng, jitter=0.12, bevel=0.025):
    """Angular beveled debris chunk (jittered cube)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    for v in bm.verts:
        v.co.x += rng.uniform(-jitter, jitter) * size[0]
        v.co.y += rng.uniform(-jitter, jitter) * size[1]
        v.co.z += rng.uniform(-jitter, jitter) * size[2]
    obj = _finish_mesh(name, bm, mat, loc, (0.0, 0.0, 0.0), None, False)
    _add_mods(obj, bevel, 0)
    return obj


# ====================================================================
# Camera helpers
# ====================================================================
def make_camera(name, lens, loc):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.clip_start = 0.05
    cam.clip_end = 600.0
    obj = bpy.data.objects.new(name, cam)
    ML.link_object(obj)
    obj.rotation_mode = "XYZ"
    obj.location = loc
    return obj


def animate_camera(cam, f0, f1, pos_fn, tgt_fn, step=3, ease=True):
    """Keys location + look-at rotation every `step` frames (no constraints, so rotation noise works)."""
    frames = list(range(f0, f1 + 1, step))
    if frames[-1] != f1:
        frames.append(f1)
    prev = None
    first = None
    for f in frames:
        u = (f - f0) / float(max(1, f1 - f0))
        if ease:
            u = u * u * (3.0 - 2.0 * u)
        pos = Vector(pos_fn(u))
        tgt = Vector(tgt_fn(u))
        q = (tgt - pos).to_track_quat("-Z", "Y")
        e = q.to_euler("XYZ", prev) if prev is not None else q.to_euler("XYZ")
        prev = e
        cam.location = pos
        cam.rotation_euler = e
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)
        if first is None:
            first = (pos.copy(), e.copy())
    # reset so later keyframe_insert calls (camera shake) re-key the true start pose
    cam.location = first[0]
    cam.rotation_euler = first[1]


def lerp_fn(a, b):
    a = Vector(a)
    b = Vector(b)
    return lambda u: a.lerp(b, u)


def orbit_fns(center, r0, r1, a0_deg, a1_deg, z0, z1, target_offset=(0.0, 0.0, 0.0)):
    center = Vector(center)
    off = Vector(target_offset)

    def pos(u):
        r = r0 + (r1 - r0) * u
        a = math.radians(a0_deg + (a1_deg - a0_deg) * u)
        z = z0 + (z1 - z0) * u
        return Vector((center.x + r * math.cos(a), center.y + r * math.sin(a), z))

    def tgt(u):
        return center + off

    return pos, tgt


def add_impact_shake(cam, start, end, strength=0.032, scale=2.2, blend_out=12):
    """Heavy rotation noise burst that decays after `start` (all three axes)."""
    anim = getattr(cam, "animation_data", None)
    if not anim or not anim.action:
        return
    for fc in iter_action_fcurves(anim.action):
        if fc.data_path == "rotation_euler":
            mod = fc.modifiers.new(type="NOISE")
            mod.scale = scale
            mod.strength = strength
            mod.phase = 7.3 * (fc.array_index + 1)
            mod.use_restricted_range = True
            mod.frame_start = start
            mod.frame_end = end
            mod.blend_in = 0
            mod.blend_out = blend_out


# ====================================================================
# Shot 1 — Night room
# ====================================================================
def build_night_room(origin):
    ox, oy, oz = origin
    wall = ML.mat_principled("S1_Wall", (0.045, 0.055, 0.10, 1.0), roughness=0.9)
    floor = ML.mat_principled("S1_Floor", (0.07, 0.045, 0.035, 1.0), roughness=0.45)
    ceil = ML.mat_principled("S1_Ceiling", (0.03, 0.035, 0.06, 1.0), roughness=0.95)
    wood = ML.mat_principled("S1_Wood", (0.10, 0.06, 0.04, 1.0), roughness=0.5)
    dark = ML.mat_principled("S1_DarkMetal", (0.02, 0.02, 0.025, 1.0), roughness=0.4, metallic=0.6)
    bed_mat = ML.mat_principled("S1_Blanket", (0.08, 0.10, 0.20, 1.0), roughness=0.9)
    pillow = ML.mat_principled("S1_Pillow", (0.55, 0.58, 0.68, 1.0), roughness=0.9)
    rug = ML.mat_principled("S1_Rug", (0.10, 0.04, 0.06, 1.0), roughness=1.0)
    frame_mat = ML.mat_principled("S1_WindowFrame", (0.01, 0.01, 0.015, 1.0), roughness=0.6)
    parts = []

    W, T = 6.0, 0.2
    y0, y1 = -3.6, 3.2
    yc = (y0 + y1) / 2.0
    D = y1 - y0
    parts.append(prim_box("S1_Floor", (W + 2 * T, D + 2 * T, T), (ox, oy + yc, -T / 2), floor))
    parts.append(prim_box("S1_Ceiling", (W + 2 * T, D + 2 * T, T), (ox, oy + yc, 3.0 + T / 2), ceil))
    parts.append(prim_box("S1_WallL", (T, D, 3.0), (ox - W / 2 - T / 2, oy + yc, 1.5), wall))
    parts.append(prim_box("S1_WallR", (T, D, 3.0), (ox + W / 2 + T / 2, oy + yc, 1.5), wall))
    parts.append(prim_box("S1_WallBack", (W + 2 * T, T, 3.0), (ox, oy + y1 + T / 2, 1.5), wall))
    parts.append(prim_box("S1_WallFront", (W + 2 * T, T, 3.0), (ox, oy + y0 - T / 2, 1.5), wall))

    # window: emissive night sky + city lights + frame bars
    wx, wz, ww, wh = ox + 0.6, 1.75, 2.0, 1.4
    sky = prim_box("S1_WindowSky", (ww, 0.02, wh), (wx, oy + y1 - 0.02, wz), ML.mat_window_sky())
    parts.append(sky)
    rng = random.Random(11)
    for i in range(26):
        px = wx + rng.uniform(-ww / 2 + 0.06, ww / 2 - 0.06)
        pz = wz + rng.uniform(-wh / 2 + 0.05, -0.05)
        s = rng.uniform(0.03, 0.09)
        col = rng.choice([(1.0, 0.78, 0.4, 1.0), (0.7, 0.9, 1.0, 1.0), (1.0, 0.5, 0.7, 1.0)])
        m = ML.mat_emission(f"S1_CityLight_{i}", col, rng.uniform(2.0, 5.0))
        parts.append(prim_box(f"S1_City_{i}", (s, 0.02, s * 1.6), (px, oy + y1 - 0.045, pz), m))
    parts.append(prim_box("S1_FrameV", (0.06, 0.05, wh + 0.1), (wx, oy + y1 - 0.06, wz), frame_mat))
    parts.append(prim_box("S1_FrameH", (ww + 0.1, 0.05, 0.06), (wx, oy + y1 - 0.06, wz), frame_mat))
    for nm, dx, dz in (("L", -ww / 2, 0), ("R", ww / 2, 0)):
        parts.append(prim_box(f"S1_FrameSide{nm}", (0.06, 0.05, wh + 0.1), (wx + dx, oy + y1 - 0.06, wz), frame_mat))
    for nm, dz in (("T", wh / 2), ("B", -wh / 2)):
        parts.append(prim_box(f"S1_FrameEdge{nm}", (ww + 0.1, 0.05, 0.06), (wx, oy + y1 - 0.06, wz + dz), frame_mat))

    # desk + monitor + lamp
    dx, dy = ox - 2.0, oy + 2.7
    parts.append(prim_box("S1_DeskTop", (1.5, 0.7, 0.05), (dx, dy, 0.75), wood, bevel=0.01))
    for i, (lx, ly) in enumerate(((-0.7, -0.3), (0.7, -0.3), (-0.7, 0.3), (0.7, 0.3))):
        parts.append(prim_box(f"S1_DeskLeg{i}", (0.05, 0.05, 0.75), (dx + lx, dy + ly, 0.375), dark))
    mon = ML.mat_emission("S1_MonitorGlow", (0.2, 0.7, 1.0, 1.0), 0.8)
    parts.append(prim_box("S1_MonitorBody", (0.95, 0.04, 0.55), (dx, dy + 0.25, 1.12), dark, bevel=0.01))
    parts.append(prim_box("S1_MonitorScreen", (0.88, 0.01, 0.48), (dx, dy + 0.225, 1.12), mon))
    parts.append(prim_box("S1_MonitorStand", (0.08, 0.2, 0.25), (dx, dy + 0.25, 0.9), dark))
    parts.append(prim_box("S1_Keyboard", (0.45, 0.16, 0.02), (dx, dy - 0.1, 0.785), dark, bevel=0.005))
    lamp_glow = ML.mat_emission("S1_LampGlow", (1.0, 0.7, 0.4, 1.0), 6.0)
    parts.append(prim_sphere("S1_LampBulb", 0.07, (dx - 0.55, dy, 1.25), lamp_glow))
    parts.append(prim_cylinder("S1_LampPole", 0.012, 0.45, (dx - 0.55, dy, 1.0), dark))

    # bed
    bx, by = ox + 2.0, oy + 1.8
    parts.append(prim_box("S1_BedBase", (1.6, 2.0, 0.4), (bx, by, 0.2), wood))
    parts.append(prim_box("S1_Mattress", (1.5, 1.9, 0.18), (bx, by, 0.49), bed_mat, bevel=0.05, smooth=False))
    parts.append(prim_box("S1_Pillow", (0.55, 0.36, 0.13), (bx, by + 0.75, 0.64), pillow, bevel=0.05, subsurf=1, smooth=True))

    # rug + neon sign
    parts.append(prim_cylinder("S1_Rug", 1.3, 0.02, (ox, oy + 0.3, 0.011), rug, seg=48, smooth=False))
    neon = ML.mat_emission("S1_Neon", (1.0, 0.1, 0.55, 1.0), 7.0)
    parts.append(prim_box("S1_NeonA", (0.04, 1.4, 0.04), (ox + 2.93, oy + 0.5, 2.1), neon))
    parts.append(prim_box("S1_NeonB", (0.04, 0.9, 0.04), (ox + 2.93, oy + 0.75, 1.85), neon))
    return parts


# ====================================================================
# Shot 2 — Globe + laser arc
# ====================================================================
def latlon_to_vec(lat_deg, lon_deg, radius=2.0, origin=Vector((0, 0, 0))):
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    return Vector(origin) + Vector((radius * math.cos(lat) * math.cos(lon),
                                    radius * math.cos(lat) * math.sin(lon),
                                    radius * math.sin(lat)))


def build_geodesic_arc(name, p_start, p_end, center, radius, lift=0.55,
                       color=(1.0, 0.25, 0.18, 1.0), start_frame=1, end_frame=45, steps=32):
    curve_data = bpy.data.curves.new(name=name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.03
    curve_data.bevel_resolution = 4
    curve_data.bevel_factor_mapping_end = "SPLINE"

    spline = curve_data.splines.new("POLY")
    spline.points.add(steps)
    v0 = (p_start - center).normalized()
    v1 = (p_end - center).normalized()
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        v = v0.slerp(v1, t).normalized()
        arc_r = radius + math.sin(math.pi * t) * lift
        pt = center + v * arc_r
        spline.points[i].co = (pt.x, pt.y, pt.z, 1.0)
        pts.append(pt)

    obj = bpy.data.objects.new(name, curve_data)
    ML.link_object(obj)
    curve_data.materials.append(ML.mat_emission(f"Mat_{name}", color, 6.5))

    curve_data.bevel_factor_end = 0.0
    curve_data.keyframe_insert("bevel_factor_end", frame=start_frame)
    curve_data.bevel_factor_end = 1.0
    curve_data.keyframe_insert("bevel_factor_end", frame=end_frame)
    return obj, pts


def build_globe_set(origin, f0, f1):
    cx, cy, cz = origin
    center = ML.make_empty("S2_GlobeCenter", origin)
    prim_sphere("S2_StarShell", 35.0, origin, ML.mat_starfield(), u=64, v=32, smooth=False, flip=True)

    ocean = prim_sphere("S2_Ocean", 2.0, origin, ML.mat_ocean(), u=64, v=32)
    land = prim_sphere("S2_Continents", 2.025, origin, ML.mat_land(), u=64, v=32)
    atmo = prim_sphere("S2_Atmosphere", 2.12, origin,
                       ML.mat_fresnel_shell("S2_AtmoMat", (0.2, 0.75, 1.0, 1.0), strength=4.0, blend=0.4, base_alpha=0.0),
                       u=64, v=32)
    for o in (land, atmo):
        ML.hide_from_shadows(o)

    c = Vector(origin)
    p_start = latlon_to_vec(22, -128, 2.0, c)
    p_end = latlon_to_vec(12, -58, 2.0, c)
    arc_f0, arc_f1 = f0 + 3, f0 + 36
    arc, pts = build_geodesic_arc("S2_LaserArc", p_start, p_end, c, 2.0, 0.55, start_frame=arc_f0, end_frame=arc_f1)

    # glowing arc head that travels with the beam
    head = prim_sphere("S2_ArcHead", 0.07, pts[0], ML.mat_emission("S2_ArcHeadMat", (1.0, 0.6, 0.45, 1.0), 12.0))
    n_pts = len(pts) - 1
    for f in range(arc_f0, arc_f1 + 1, 2):
        u = (f - arc_f0) / float(arc_f1 - arc_f0)
        idx = min(n_pts, int(round(u * n_pts)))
        head.location = pts[idx]
        head.keyframe_insert("location", frame=f)
    head.location = pts[-1]
    head.keyframe_insert("location", frame=arc_f1)
    set_interpolation(head, "LINEAR", "location")

    # launch + target markers
    prim_sphere("S2_LaunchMarker", 0.06, p_start, ML.mat_emission("S2_LaunchMat", (1.0, 0.8, 0.3, 1.0), 6.0))
    n_vec = (p_end - c).normalized()
    pin = prim_sphere("S2_TargetPin", 0.06, p_end, ML.mat_emission("S2_PinMat", (1.0, 0.25, 0.18, 1.0), 9.0))
    pin.scale = (0.0, 0.0, 0.0)
    pin.keyframe_insert("scale", frame=arc_f1 - 1)
    pin.scale = (1.0, 1.0, 1.0)
    pin.keyframe_insert("scale", frame=arc_f1 + 2)

    # pulsing radar rings tangent to the globe at the target
    rot = Vector((0, 0, 1)).rotation_difference(n_vec).to_euler()
    ring_pos = c + n_vec * 2.03
    for i in range(3):
        ps = arc_f1 - 2 + 6 * i
        m = ML.mat_emission(f"S2_RingMat_{i}", (1.0, 0.3, 0.22, 1.0), 0.0)
        ring = prim_torus(f"S2_Ring_{i}", 0.35, 0.012, ring_pos, m, rot=rot, major_seg=48, minor_seg=8)
        ring.scale = (0.1, 0.1, 0.1)
        ring.keyframe_insert("scale", frame=ps)
        ring.scale = (1.3, 1.3, 1.3)
        ring.keyframe_insert("scale", frame=ps + 20)
        em = ML.emission_node(m)
        sock = em.inputs["Strength"]
        sock.default_value = 0.0
        sock.keyframe_insert("default_value", frame=ps)
        sock.default_value = 8.0
        sock.keyframe_insert("default_value", frame=ps + 3)
        sock.default_value = 0.0
        sock.keyframe_insert("default_value", frame=ps + 20)

    lights = ML.lights_globe(origin, center)
    return {"center": center, "arc_mid": pts[len(pts) // 2], "arc_end": p_end, "lights": lights}


# ====================================================================
# Shot 3 — Amber X-ray cutaway
# ====================================================================
def build_xray_set(origin, f0, f1):
    cx, cy, cz = origin
    dev_z = cz + 1.2
    center = ML.make_empty("S3_DeviceCenter", (cx, cy, dev_z))
    prim_sphere("S3_BlackShell", 25.0, (cx, cy, cz), ML.mat_black("S3_ShellMat"), u=48, v=24, smooth=False, flip=True)

    floor_mat = ML.mat_principled("S3_FloorMat", (0.01, 0.01, 0.012, 1.0), roughness=0.10)
    prim_cylinder("S3_Floor", 6.0, 0.02, (cx, cy, cz - 0.01), floor_mat, seg=64, smooth=False)

    amber = ML.make_xray_amber_material()
    amber_edge = ML.mat_emission("S3_AmberEdge", (1.0, 0.5, 0.08, 1.0), 4.5)
    metal = ML.mat_principled("S3_BrushedMetal", (0.82, 0.84, 0.88, 1.0), roughness=0.28, metallic=1.0)
    metal_dark = ML.mat_principled("S3_DarkMetal", (0.2, 0.21, 0.24, 1.0), roughness=0.35, metallic=1.0)
    bolt_mat = ML.mat_emission("S3_Bolts", (0.2, 0.9, 1.0, 1.0), 4.0)

    pi2 = (math.pi / 2, 0.0, 0.0)
    housing = prim_cylinder("S3_Housing", 0.95, 0.46, (cx, cy, dev_z), amber, rot=pi2, seg=64)
    ML.hide_from_shadows(housing)
    for sgn in (-1, 1):
        prim_torus(f"S3_HousingRim_{sgn}", 0.95, 0.014, (cx, cy + sgn * 0.23, dev_z), amber_edge,
                   rot=pi2, major_seg=64, minor_seg=8)
    base = prim_box("S3_Base", (0.8, 0.5, 0.32), (cx, cy, cz + 0.16 + 0.0), amber)
    ML.hide_from_shadows(base)
    prim_box("S3_BaseEdge", (0.82, 0.52, 0.02), (cx, cy, cz + 0.32), amber_edge)

    # opaque internals: axle + spinning notched disc
    prim_cylinder("S3_Axle", 0.07, 0.9, (cx, cy, dev_z), metal_dark, rot=pi2, seg=24)
    pivot = ML.make_empty("S3_DiscPivot", (cx, cy, dev_z), size=0.2)
    pivot.rotation_euler = pi2
    disc = prim_extrude_poly("S3_Disc", gear_outline(24, 0.70, 0.80), 0.06, (0, 0, 0), metal, parent=pivot)
    prim_cylinder("S3_Hub", 0.16, 0.12, (0, 0, 0), metal_dark, parent=disc, seg=24)
    for i in range(8):
        a = 2 * math.pi * i / 8
        prim_cylinder(f"S3_Bolt_{i}", 0.02, 0.085, (0.5 * math.cos(a), 0.5 * math.sin(a), 0), bolt_mat, parent=disc, seg=10)
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.26
        prim_cylinder(f"S3_Cutout_{i}", 0.07, 0.07, (0.31 * math.cos(a), 0.31 * math.sin(a), 0),
                      metal_dark, parent=disc, seg=16)

    disc.rotation_euler = (0.0, 0.0, 0.0)
    disc.keyframe_insert("rotation_euler", index=2, frame=f0)
    disc.rotation_euler = (0.0, 0.0, 2.0 * math.pi * 12.6)
    disc.keyframe_insert("rotation_euler", index=2, frame=f1)
    set_interpolation(disc, "LINEAR", "rotation_euler")

    # soft reflection panels (invisible to the camera) so the metal has something to mirror
    panel = ML.mat_emission("S3_ReflPanel", (1.0, 1.0, 1.0, 1.0), 3.0)
    for i, (px, py, pz, sz) in enumerate(((-4.5, -2.0, cz + 2.0, (0.2, 3.0, 2.5)),
                                          (4.5, -2.5, cz + 1.5, (0.2, 3.0, 2.0)),
                                          (0.0, -3.5, cz + 4.5, (4.0, 1.0, 0.1)))):
        p = prim_box(f"S3_Panel_{i}", sz, (cx + px, cy + py, pz), panel)
        ML.hide_from_camera(p)
        ML.hide_from_shadows(p)

    lights = ML.lights_xray(origin, center)
    return {"center": center, "disc": disc, "lights": lights}


# ====================================================================
# Shot 4 — Red-alarm corridor + shatter
# ====================================================================
def build_corridor_set(origin, f0, f1, hit):
    ox, oy, oz = origin
    rng = random.Random(404)
    concrete = ML.mat_concrete("S4_Concrete", (0.17, 0.17, 0.18, 1.0))
    floor_mat = ML.mat_principled("S4_Floor", (0.05, 0.05, 0.055, 1.0), roughness=0.3)
    ceil_mat = ML.mat_concrete("S4_CeilingConcrete", (0.10, 0.10, 0.11, 1.0))

    Wc, Hc = 4.2, 3.4
    y0, y1, T = -9.2, 9.2, 0.3
    L = y1 - y0
    yc = (y0 + y1) / 2.0
    prim_box("S4_Floor", (Wc + 2 * T, L, T), (ox, oy + yc, -T / 2), floor_mat)
    prim_box("S4_Ceiling", (Wc + 2 * T, L, T), (ox, oy + yc, Hc + T / 2), ceil_mat)
    prim_box("S4_WallL", (T, L, Hc), (ox - Wc / 2 - T / 2, oy + yc, Hc / 2), concrete)
    prim_box("S4_WallR", (T, L, Hc), (ox + Wc / 2 + T / 2, oy + yc, Hc / 2), concrete)
    prim_box("S4_EndBack", (Wc + 2 * T, T, Hc), (ox, oy + y1 + T / 2, Hc / 2), concrete)
    prim_box("S4_EndFront", (Wc + 2 * T, T, Hc), (ox, oy + y0 - T / 2, Hc / 2), concrete)

    # ---- ceiling fluorescent strips (some flicker)
    strip_ys = (-6.0, -3.2, -0.4, 1.6)
    flicker = {1: (0.0, 1.0, 0.1, 1.0, 0.0, 1.0), 3: (1.0, 0.0, 1.0, 0.05, 1.0, 1.0)}
    for i, sy in enumerate(strip_ys):
        sm = ML.mat_emission(f"S4_StripMat_{i}", (0.8, 0.95, 1.0, 1.0), 5.0)
        prim_box(f"S4_Strip_{i}", (0.22, 1.6, 0.04), (ox, oy + sy, Hc - 0.03), sm)
        li = ML.add_light(f"S4_StripLight_{i}", "AREA", (ox, oy + sy, Hc - 0.08), ML.LIGHT_CORRIDOR["strip"],
                          (0.8, 0.95, 1.0), size=0.5, size_y=1.6)
        li.rotation_euler = (0.0, 0.0, 0.0)  # area lights point down (-Z) by default
        if i in flicker:
            pat = flicker[i]
            em = ML.emission_node(sm)
            for k, v in enumerate(pat):
                fr = f0 + 6 + k * 7
                em.inputs["Strength"].default_value = 5.0 * v
                em.inputs["Strength"].keyframe_insert("default_value", frame=fr)
                li.data.energy = ML.LIGHT_CORRIDOR["strip"] * v
                li.data.keyframe_insert("energy", frame=fr)

    # ---- rotating / pulsing red alarm beacons
    beacons = ((-1.9, -3.0), (1.9, -0.2), (-1.9, 1.4))
    for i, (bx, by) in enumerate(beacons):
        pivot = ML.make_empty(f"S4_BeaconPivot_{i}", (ox + bx, oy + by, Hc - 0.3), size=0.15)
        bm_mat = ML.mat_emission(f"S4_BeaconMat_{i}", (1.0, 0.04, 0.05, 1.0), 4.0)
        prim_sphere(f"S4_BeaconDome_{i}", 0.11, (0, 0, 0), bm_mat, parent=pivot, scale=(1, 1, 0.8))
        spot = ML.add_light(f"S4_BeaconSpot_{i}", "SPOT", (0, 0, 0), ML.LIGHT_CORRIDOR["beacon_spot"],
                            (1.0, 0.04, 0.06), size=0.1, parent=pivot, spot_size=math.radians(58), spot_blend=0.6)
        spot.rotation_euler = (math.pi / 2, 0.0, 0.0)  # beam along the pivot's +Y, swept by pivot Z-rotation
        pivot.rotation_euler = (0.0, 0.0, 0.0)
        pivot.keyframe_insert("rotation_euler", index=2, frame=f0)
        pivot.rotation_euler = (0.0, 0.0, 2.0 * math.pi * 3.0 * (1 if i % 2 == 0 else -1))
        pivot.keyframe_insert("rotation_euler", index=2, frame=f1)
        set_interpolation(pivot, "LINEAR", "rotation_euler")
        em = ML.emission_node(bm_mat)
        for f in range(f0, f1 + 1, 3):
            ph = (f - f0) / 30.0 * 2 * math.pi * 2.5 + i * 1.7
            em.inputs["Strength"].default_value = 1.0 + 7.0 * max(0.0, math.sin(ph)) ** 2
            em.inputs["Strength"].keyframe_insert("default_value", frame=f)
        fill = ML.add_light(f"S4_BeaconFill_{i}", "POINT", (ox + bx * 0.6, oy + by, Hc - 0.6), 40.0,
                            (1.0, 0.05, 0.08), size=0.3)
        for f in range(f0, f1 + 1, 3):
            ph = (f - f0) / 30.0 * 2 * math.pi * 2.5 + i * 1.7
            fill.data.energy = 40.0 + 800.0 * max(0.0, math.sin(ph)) ** 2
            fill.data.keyframe_insert("energy", frame=f)

    # ---- cold backlight behind the wall so the monster reads as a silhouette
    target = ML.make_empty("S4_BackTarget", (ox, oy + 1.0, 1.7))
    back = ML.add_light("S4_Backlight", "AREA", (ox, oy + 6.5, 1.7), ML.LIGHT_CORRIDOR["backlight"],
                        (0.6, 0.8, 1.0), size=4.0)
    ML.aim_at(back, target)

    # ---- 24 beveled chunks making up the wall panel (6 x 4), burst at `hit`
    wall_y = oy + 2.5
    cols, rows = 6, 4
    cw, ch = Wc / cols, Hc / rows
    chunk_mat = ML.mat_concrete("S4_ChunkMat", (0.19, 0.19, 0.2, 1.0), brick_scale=2.0)
    chunks = []
    for r in range(rows):
        for c in range(cols):
            px = ox - Wc / 2 + cw * (c + 0.5)
            pz = ch * (r + 0.5)
            size = (cw * 1.04, 0.45, ch * 1.04)
            ob = prim_chunk(f"S4_Chunk_{r}_{c}", size, (px, wall_y, pz), chunk_mat, rng)
            chunks.append(ob)
    g = 9.8
    frames = [hit - 1] + list(range(hit, f1 + 1, 2))
    if frames[-1] != f1:
        frames.append(f1)
    for ob in chunks:
        p0 = Vector(ob.location)
        rx, rz = p0.x - ox, p0.z - Hc / 2
        vel = Vector((rx * 1.4 + rng.uniform(-0.6, 0.6),
                      -rng.uniform(3.0, 7.5),
                      rz * 1.5 + rng.uniform(0.5, 3.2)))
        w = Vector([rng.choice((-1, 1)) * rng.uniform(6.7, 13.4) for _ in range(3)])
        for f in frames:
            t = max(0.0, (f - hit) / 30.0)
            pos = p0 + vel * t + Vector((0.0, 0.0, -0.5 * g * t * t))
            pos.z = max(pos.z, 0.15)
            ob.location = pos
            ob.rotation_euler = (w.x * t, w.y * t, w.z * t)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)

    # ---- impact flash (3 frames) + expanding dust puffs
    flash = ML.add_light("S4_ImpactFlash", "POINT", (ox, wall_y - 0.6, 1.7), 0.0, (1.0, 0.9, 0.7), size=0.5)
    for fr, val in ((hit - 1, 0.0), (hit, 9000.0), (hit + 2, 4000.0), (hit + 3, 0.0)):
        flash.data.energy = val
        flash.data.keyframe_insert("energy", frame=fr)

    dust_mat = ML.mat_dust("S4_DustMat")
    mixn = next(n for n in dust_mat.node_tree.nodes if n.type == "MIX_SHADER")
    for fr, val in ((hit - 1, 0.0), (hit + 2, 0.55), (hit + 38, 0.0)):
        mixn.inputs[0].default_value = val
        mixn.inputs[0].keyframe_insert("default_value", frame=fr)
    for i in range(8):
        px = ox + rng.uniform(-1.6, 1.6)
        pz = rng.uniform(0.4, 3.0)
        pf = prim_sphere(f"S4_Dust_{i}", 0.5, (px, wall_y - 0.3, pz), dust_mat, u=16, v=10)
        pf.scale = (0.0, 0.0, 0.0)
        pf.keyframe_insert("scale", frame=hit - 1)
        pf.scale = (0.4, 0.4, 0.4)
        pf.keyframe_insert("scale", frame=hit + 1)
        pf.scale = (1.8 + rng.uniform(0, 0.8),) * 3
        pf.keyframe_insert("scale", frame=hit + 38)
        pf.location = (px, wall_y - 0.3, pz)
        pf.keyframe_insert("location", frame=hit - 1)
        pf.location = (px + rng.uniform(-0.5, 0.5), wall_y - 2.2 - rng.uniform(0, 1.2), pz + rng.uniform(0.0, 0.6))
        pf.keyframe_insert("location", frame=hit + 38)
        ML.hide_from_shadows(pf)

    return {"chunks": chunks, "wall_y": wall_y, "flash": flash}
