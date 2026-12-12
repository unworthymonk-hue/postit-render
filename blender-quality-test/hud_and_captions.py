"""hud_and_captions.py — Zero-Spike Parametric Stadium HUD Pills, Tack-Sharp Captions & SRT Export."""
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
    r = height * 0.5
    hx = max(0.001, width - height) * 0.5
    pts = []
    for i in range(arc_segs + 1):
        a = -math.pi * 0.5 + (math.pi * i) / arc_segs
        pts.append((hx + math.cos(a) * r, math.sin(a) * r))
    for i in range(arc_segs + 1):
        a = math.pi * 0.5 + (math.pi * i) / arc_segs
        pts.append((-hx + math.cos(a) * r, math.sin(a) * r))
    return pts


def create_hud_pill(cam_obj, text, accent_color=(0.24, 0.95, 0.80),
                    start_frame=1, end_frame=60, pop_delay=4, collection=None):
    col = collection or ensure_collection("HUD_Overlays")
    dist = 1.0
    vis_w, vis_h = _frame_dims_at_dist(cam_obj, dist)

    y_pos = vis_h * 0.35
    pill_h = vis_h * 0.056
    pill_w = min(vis_w * 0.72, max(vis_w * 0.42, pill_h * (0.44 * len(text) + 1.35)))
    tube_r = pill_h * 0.042

    root = create_empty(f"HUD_{text[:12]}", location=(0.0, y_pos, -dist), parent=cam_obj, collection=col)

    mat_bg = make_emission_mat("Mat_HUD_Obsidian", (0.014, 0.020, 0.032), strength=0.80)
    mat_border = make_emission_mat(f"Mat_HUD_Border_{text[:10]}", accent_color, strength=3.4)
    mat_text = make_emission_mat("Mat_HUD_WhiteTxt", (1.0, 1.0, 1.0), strength=0.96)

    pts = _stadium_2d_points(pill_w, pill_h, arc_segs=20)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, y, 0.0)) for x, y in pts])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fill_obj = create_mesh_obj(f"HUD_Fill_{text[:10]}", bm, material=mat_bg, smooth=False, parent=root, collection=col)
    disable_shadow(fill_obj)

    cdata = bpy.data.curves.new(name=f"HUD_Ring_{text[:10]}", type="CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = tube_r
    cdata.bevel_resolution = 4
    sp = cdata.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, (x, y) in enumerate(pts):
        sp.points[i].co = (x, y, 0.001, 1.0)
    sp.use_cyclic_u = True
    ring_obj = bpy.data.objects.new(f"HUD_Ring_{text[:10]}", cdata)
    ring_obj.data.materials.append(mat_border)
    ring_obj.parent = root
    disable_shadow(ring_obj)
    link_obj(ring_obj, col)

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
