"""hud_and_captions.py — Camera-locked 3D HUD Pill Badges, optional 3D captions & SRT exporter."""
import bpy
import bmesh
from mathutils import Vector

from compat_bpy import (
    ensure_collection,
    create_empty,
    create_mesh_obj,
    set_visibility_window,
    set_interpolation,
    link_obj,
)
from materials_and_lighting import make_principled_mat, make_emission_mat


def _frame_dimensions_at_dist(cam_obj, dist=1.0):
    """Exact visible (width, height) at distance `dist` in front of a VERTICAL-fit 9:16 camera."""
    lens = cam_obj.data.lens
    sensor_h = cam_obj.data.sensor_height
    h = dist * (sensor_h / lens)
    w = h * (1080.0 / 1920.0)
    return w, h


def _make_rounded_rect(name, width, height, depth, radius, material, parent, col, loc=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((width, height, depth)), verts=bm.verts)
    vert_edges = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > depth * 0.5]
    if vert_edges and radius > 0.0:
        bmesh.ops.bevel(bm, geom=vert_edges, offset=radius, segments=6, affect="EDGES", clamp_overlap=True)
    return create_mesh_obj(name, bm, location=loc, material=material, smooth=False, parent=parent, collection=col)


def create_hud_pill(cam_obj, text, accent_color=(0.27, 0.95, 0.78),
                    start_frame=1, end_frame=60, pop_delay=4, collection=None):
    """
    Creates a top-center floating dark pill callout badge with glowing cyan or crimson border,
    parented directly to the shot camera and popping in with a crisp 5-frame overshoot.
    """
    col = collection or ensure_collection("HUD_Overlays")
    dist = 1.0
    vis_w, vis_h = _frame_dimensions_at_dist(cam_obj, dist)

    # Safe top-center position (~14% below top edge of 9:16 frame)
    y_pos = vis_h * 0.34
    pill_w = min(vis_w * 0.76, max(vis_w * 0.42, vis_w * (0.045 * len(text) + 0.14)))
    pill_h = vis_h * 0.060
    border = pill_h * 0.095

    root = create_empty(f"HUD_{text[:12]}", location=(0.0, y_pos, -dist), parent=cam_obj, collection=col)

    mat_bg = make_principled_mat("Mat_HUD_DarkGlass", (0.03, 0.045, 0.075), roughness=0.25, alpha=0.88)
    mat_border = make_emission_mat(f"Mat_HUD_Border_{text[:10]}", accent_color, strength=4.2)
    mat_text = make_emission_mat("Mat_HUD_WhiteText", (1.0, 1.0, 1.0), strength=2.6)

    # Thin glowing accent backing border
    _make_rounded_rect(
        f"HUD_Border_{text[:10]}", pill_w + border * 2.0, pill_h + border * 2.0, 0.002,
        radius=(pill_h + border * 2.0) * 0.48, material=mat_border, parent=root, col=col, loc=(0, 0, -0.002)
    )
    # Dark obsidian pill foreground
    _make_rounded_rect(
        f"HUD_Fill_{text[:10]}", pill_w, pill_h, 0.003,
        radius=pill_h * 0.48, material=mat_bg, parent=root, col=col, loc=(0, 0, 0.0)
    )

    # Centered uppercase white label
    t_data = bpy.data.curves.new(name=f"HUD_Txt_{text[:10]}", type="FONT")
    t_data.body = text.upper()
    t_data.align_x = "CENTER"
    t_data.align_y = "CENTER"
    t_data.size = pill_h * 0.50
    t_data.extrude = 0.0005
    t_obj = bpy.data.objects.new(f"HUD_Txt_{text[:10]}", t_data)
    t_obj.location = Vector((0.0, -pill_h * 0.03, 0.003))
    t_obj.data.materials.append(mat_text)
    t_obj.parent = root
    link_obj(t_obj, col)

    # Pop-in overshoot scale animation + strict visibility window
    f_pop = start_frame + pop_delay
    root.scale = (0.01, 0.01, 1.0)
    root.keyframe_insert("scale", frame=max(1, f_pop - 1))
    root.scale = (1.08, 1.08, 1.0)
    root.keyframe_insert("scale", frame=f_pop + 3)
    root.scale = (1.0, 1.0, 1.0)
    root.keyframe_insert("scale", frame=f_pop + 6)
    set_interpolation(root, "BEZIER")

    for obj in [root] + list(root.children):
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
    """Writes clean 1-2 word CapCut-ready captions.srt."""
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
    Optional (--burn-captions): builds bold lower-third camera-locked white 3D captions
    with crisp black offset outline backing matching viral Shorts typography.
    shot_map: list of (start_frame, end_frame, cam_obj)
    """
    col = ensure_collection("Burned_Captions")
    mat_white = make_emission_mat("Mat_Cap_White", (1.0, 1.0, 1.0), strength=2.8)
    mat_black = make_emission_mat("Mat_Cap_Outline", (0.0, 0.0, 0.0), strength=0.0)

    def find_cam(frame):
        for s0, s1, cam in shot_map:
            if s0 <= frame <= s1:
                return cam
        return shot_map[-1][2]

    for idx, (f_start, f_end, text) in enumerate(caption_entries):
        cam = find_cam(f_start)
        dist = 0.92
        _, vis_h = _frame_dimensions_at_dist(cam, dist)
        y_pos = -vis_h * 0.27  # Lower-third Shorts safe zone

        root = create_empty(f"Cap_{idx:02d}", location=(0.0, y_pos, -dist), parent=cam, collection=col)

        # Front white text
        t_data = bpy.data.curves.new(name=f"CapTxt_{idx:02d}", type="FONT")
        t_data.body = text.upper()
        t_data.align_x = "CENTER"
        t_data.align_y = "CENTER"
        t_data.size = vis_h * 0.048
        t_data.extrude = 0.001
        t_obj = bpy.data.objects.new(f"CapTxt_{idx:02d}", t_data)
        t_obj.location = Vector((0.0, 0.0, 0.004))
        t_obj.data.materials.append(mat_white)
        t_obj.parent = root
        link_obj(t_obj, col)

        # Crisp thick black outline shadow behind text
        o_data = bpy.data.curves.new(name=f"CapOut_{idx:02d}", type="FONT")
        o_data.body = text.upper()
        o_data.align_x = "CENTER"
        o_data.align_y = "CENTER"
        o_data.size = vis_h * 0.048
        o_data.offset = vis_h * 0.0028
        o_data.extrude = 0.001
        o_obj = bpy.data.objects.new(f"CapOut_{idx:02d}", o_data)
        o_obj.location = Vector((0.0, -vis_h * 0.003, 0.0))
        o_obj.data.materials.append(mat_black)
        o_obj.parent = root
        link_obj(o_obj, col)

        # Snappy pop-in scale
        root.scale = (0.82, 0.82, 1.0)
        root.keyframe_insert("scale", frame=f_start)
        root.scale = (1.05, 1.05, 1.0)
        root.keyframe_insert("scale", frame=min(f_end, f_start + 2))
        root.scale = (1.0, 1.0, 1.0)
        root.keyframe_insert("scale", frame=min(f_end, f_start + 4))

        for obj in (root, t_obj, o_obj):
            set_visibility_window(obj, f_start, f_end)
