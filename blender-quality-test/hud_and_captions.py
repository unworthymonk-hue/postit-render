"""
hud_and_captions.py — Zero-Spike Parametric Stadium HUD Pills, Crisp Bold Captions & SRT Exporter.

Fixes over v1:
- Eliminates horizontal bevel spikes completely by generating exact 2D semicircle-arc stadium polygons
- Uses a hollow closed neon perimeter CURVE + deep opaque obsidian inner glass (no pink/mint color washout!)
- Auto-loads bold system font + sets white text emission to 0.92 (below bloom threshold -> zero blurry text halos!)
- Disables shadow casting on all HUD & caption elements
"""
import math
import bpy
import bmesh
from mathutils import Vector

from compat_bpy import (
    ensure_collection,
    create_empty,
    create_mesh_obj,
    disable_shadow,
    load_bold_font,
    set_visibility_window,
    set_interpolation,
    link_obj,
)
from materials_and_lighting import make_emission_mat


def _frame_dims_at_dist(cam_obj, dist=1.0):
    lens = cam_obj.data.lens
    sensor_h = cam_obj.data.sensor_height
    h = dist * (sensor_h / lens)
    w = h * (1080.0 / 1920.0)
    return w, h


def _stadium_2d_points(width, height, arc_segs=20):
    """Returns clean CCW perimeter points of a true rounded pill (stadium) centered at (0,0)."""
    r = height * 0.5
    straight = max(0.001, width - height)
    hx = straight * 0.5
    pts = []
    # Right semicircle (-pi/2 -> +pi/2)
    for i in range(arc_segs + 1):
        a = -math.pi * 0.5 + (math.pi * i) / arc_segs
        pts.append((hx + math.cos(a) * r, math.sin(a) * r))
    # Left semicircle (+pi/2 -> +3*pi/2)
    for i in range(arc_segs + 1):
        a = math.pi * 0.5 + (math.pi * i) / arc_segs
        pts.append((-hx + math.cos(a) * r, math.sin(a) * r))
    return pts


def _make_stadium_disc(name, width, height, material, parent, col, z=0.0):
    pts = _stadium_2d_points(width, height, arc_segs=20)
    bm = bmesh.new()
    verts = [bm.verts.new((x, y, z)) for x, y in pts]
    bm.faces.new(verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_obj(name, bm, material=material, smooth=False, parent=parent, collection=col)
    disable_shadow(obj)
    return obj


def _make_stadium_neon_outline(name, width, height, tube_radius, material, parent, col, z=0.0015):
    pts = _stadium_2d_points(width, height, arc_segs=20)
    cdata = bpy.data.curves.new(name=name, type="CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = tube_radius
    cdata.bevel_resolution = 4
    spline = cdata.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for i, (x, y) in enumerate(pts):
        spline.points[i].co = (x, y, z, 1.0)
    spline.use_cyclic_u = True

    obj = bpy.data.objects.new(name, cdata)
    obj.data.materials.append(material)
    obj.parent = parent
    disable_shadow(obj)
    return link_obj(obj, col)


def create_hud_pill(cam_obj, text, accent_color=(0.24, 0.95, 0.80),
                    start_frame=1, end_frame=60, pop_delay=4, collection=None):
    """
    Sleek top-center dark obsidian pill badge with razor-sharp thin glowing neon border.
    Zero bevel artifacts, zero shadow casting, zero color washout.
    """
    col = collection or ensure_collection("HUD_Overlays")
    dist = 1.0
    vis_w, vis_h = _frame_dims_at_dist(cam_obj, dist)

    y_pos = vis_h * 0.35
    pill_h = vis_h * 0.056
    pill_w = min(vis_w * 0.72, max(vis_w * 0.42, pill_h * (0.44 * len(text) + 1.35)))
    tube_r = pill_h * 0.042

    root = create_empty(f"HUD_{text[:12]}", location=(0.0, y_pos, -dist), parent=cam_obj, collection=col)

    # Pure deep obsidian dark pill fill (below bloom threshold -> stays rich dark!)
    mat_bg = make_emission_mat("Mat_HUD_Obsidian", (0.014, 0.020, 0.032), strength=0.80)
    # Crisp glowing neon outline tube (above bloom threshold -> tight subtle neon glow!)
    mat_border = make_emission_mat(f"Mat_HUD_Border_{text[:10]}", accent_color, strength=3.4)
    # Crisp non-blooming white text
    mat_text = make_emission_mat("Mat_HUD_WhiteTxt", (1.0, 1.0, 1.0), strength=0.96)

    fill_obj = _make_stadium_disc(f"HUD_Fill_{text[:10]}", pill_w, pill_h, mat_bg, root, col, z=0.0)
    ring_obj = _make_stadium_neon_outline(f"HUD_Ring_{text[:10]}", pill_w, pill_h, tube_r, mat_border, root, col, z=0.001)

    bold_font = load_bold_font()
    t_data = bpy.data.curves.new(name=f"HUD_Txt_{text[:10]}", type="FONT")
    t_data.body = text.upper()
    t_data.align_x = "CENTER"
    t_data.align_y = "CENTER"
    t_data.size = pill_h * 0.46
    t_data.extrude = 0.0004
    if bold_font is not None:
        t_data.font = bold_font
    t_obj = bpy.data.objects.new(f"HUD_Txt_{text[:10]}", t_data)
    t_obj.location = Vector((0.0, -pill_h * 0.02, 0.0025))
    t_obj.data.materials.append(mat_text)
    t_obj.parent = root
    disable_shadow(t_obj)
    link_obj(t_obj, col)

    # Crisp 5-frame pop-in overshoot
    f_pop = start_frame + pop_delay
    root.scale = (0.01, 0.01, 1.0)
    root.keyframe_insert("scale", frame=max(1, f_pop - 1))
    root.scale = (1.06, 1.06, 1.0)
    root.keyframe_insert("scale", frame=f_pop + 3)
    root.scale = (1.0, 1.0, 1.0)
    root.keyframe_insert("scale", frame=f_pop + 6)
    set_interpolation(root, "BEZIER")

    for obj in (root, fill_obj, ring_obj, t_obj):
        set_visibility_window(obj, f_pop, end_frame)

    return root


def _fmt_srt_time(seconds):
    ms_total = int(round(seconds * 1000.0))
    hrs = ms_total // 3600000
    ms_total %= 3600000
    mins = ms_total // 60000
    ms_total %= 60000
    secs = ms_total // 1000
    ms = ms_total % 1000
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def export_srt(filepath, caption_entries, fps=30):
    lines = []
    for idx, (f_start, f_end, text) in enumerate(caption_entries, start=1):
        t0 = _fmt_srt_time((f_start - 1) / float(fps))
        t1 = _fmt_srt_time(f_end / float(fps))
        lines.append(f"{idx}\n{t0} --> {t1}\n{text.upper()}\n")
    with open(filepath, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"[hud_and_captions] Exported SRT: {filepath}")


def build_burned_captions(shot_map, caption_entries):
    """
    Razor-sharp bold ALL-CAPS lower-third captions (emission=0.95 < bloom threshold 1.30 -> ZERO fuzzy halo!).
    """
    col = ensure_collection("Burned_Captions")
    mat_white = make_emission_mat("Mat_Cap_SharpWhite", (1.0, 1.0, 1.0), strength=0.95)
    mat_black = make_emission_mat("Mat_Cap_SharpOutline", (0.0, 0.0, 0.0), strength=0.0)
    bold_font = load_bold_font()

    def find_cam(frame):
        for s0, s1, cam in shot_map:
            if s0 <= frame <= s1:
                return cam
        return shot_map[-1][2]

    for idx, (f_start, f_end, text) in enumerate(caption_entries):
        cam = find_cam(f_start)
        dist = 0.90
        _, vis_h = _frame_dims_at_dist(cam, dist)
        y_pos = -vis_h * 0.27

        root = create_empty(f"Cap_{idx:02d}", location=(0.0, y_pos, -dist), parent=cam, collection=col)

        t_data = bpy.data.curves.new(name=f"CapTxt_{idx:02d}", type="FONT")
        t_data.body = text.upper()
        t_data.align_x = "CENTER"
        t_data.align_y = "CENTER"
        t_data.size = vis_h * 0.044
        t_data.extrude = 0.0005
        if bold_font is not None:
            t_data.font = bold_font
        t_obj = bpy.data.objects.new(f"CapTxt_{idx:02d}", t_data)
        t_obj.location = Vector((0.0, 0.0, 0.003))
        t_obj.data.materials.append(mat_white)
        t_obj.parent = root
        disable_shadow(t_obj)
        link_obj(t_obj, col)

        o_data = bpy.data.curves.new(name=f"CapOut_{idx:02d}", type="FONT")
        o_data.body = text.upper()
        o_data.align_x = "CENTER"
        o_data.align_y = "CENTER"
        o_data.size = vis_h * 0.044
        o_data.offset = vis_h * 0.0030
        o_data.extrude = 0.0005
        if bold_font is not None:
            o_data.font = bold_font
        o_obj = bpy.data.objects.new(f"CapOut_{idx:02d}", o_data)
        o_obj.location = Vector((0.0, -vis_h * 0.0025, 0.0))
        o_obj.data.materials.append(mat_black)
        o_obj.parent = root
        disable_shadow(o_obj)
        link_obj(o_obj, col)

        root.scale = (0.86, 0.86, 1.0)
        root.keyframe_insert("scale", frame=f_start)
        root.scale = (1.04, 1.04, 1.0)
        root.keyframe_insert("scale", frame=min(f_end, f_start + 2))
        root.scale = (1.0, 1.0, 1.0)
        root.keyframe_insert("scale", frame=min(f_end, f_start + 4))

        for obj in (root, t_obj, o_obj):
            set_visibility_window(obj, f_start, f_end)
