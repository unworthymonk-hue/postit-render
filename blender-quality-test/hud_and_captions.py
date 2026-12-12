"""hud_and_captions.py — camera-parented HUD pill badges, floating callouts, SRT + burned-in captions."""
import bpy

import materials_and_lighting as ML
import environments_and_vfx as E
from compat_bpy import set_visibility_window

FPS = 30

# (start_s, end_s, text) — 1-2 word word-by-word captions over the 8-second test
CAPTIONS = [
    (0.0, 0.65, "YOUR PHONE"),
    (0.65, 1.35, "LIGHTS UP"),
    (1.35, 2.0, "IN THE DARK"),
    (2.0, 3.0, "IT ALREADY"),
    (3.0, 4.0, "FOUND YOU"),
    (4.0, 5.0, "ONE THOUSAND"),
    (5.0, 6.0, "SPINS PER SECOND"),
    (6.0, 7.0, "NOTHING"),
    (7.0, 8.0, "CAN STOP IT"),
]


def visible_height(distance, lens, sensor=36.0):
    """World height visible at `distance` (portrait frames fit the 36mm sensor to the long side)."""
    return distance * sensor / lens


def _fmt(t):
    ms = int(round(t * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(path):
    lines = []
    for i, (a, b, txt) in enumerate(CAPTIONS, 1):
        lines += [str(i), f"{_fmt(a)} --> {_fmt(b)}", txt, ""]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def make_text(name, body, size, mat, loc, parent=None, weight=0.02):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.bevel_depth = size * weight  # thickens strokes (poor-man's bold)
    obj = bpy.data.objects.new(name, cu)
    ML.link_object(obj)
    obj.data.materials.append(mat)
    obj.location = loc
    if parent is not None:
        obj.parent = parent
    ML.hide_from_shadows(obj)
    return obj


def make_badge(name, text, parent, loc, width, height, border_rgb, text_rgb=(1.0, 1.0, 1.0), face_cam=None):
    """Dark-glass pill with glowing border + centered text. Returns the root empty."""
    root = ML.make_empty(name, loc, parent=parent, size=0.05)
    t = height * 0.06
    border = ML.mat_emission(f"{name}_Border", (*border_rgb, 1.0), 6.0)
    back = ML.mat_principled(f"{name}_Back", (0.043, 0.063, 0.094, 1.0), roughness=0.15, metallic=0.0)
    txt = ML.mat_emission(f"{name}_Text", (*text_rgb, 1.0), 2.5)
    pad = height * 0.07
    b1 = E.prim_extrude_poly(f"{name}_BorderPill", E.pill_outline(width + pad, height + pad), t,
                             (0, 0, -t), border, parent=root)
    b2 = E.prim_extrude_poly(f"{name}_BackPill", E.pill_outline(width, height), t,
                             (0, 0, 0), back, parent=root)
    tx = make_text(f"{name}_Text", text, height * 0.46, txt, (0, 0, t * 0.8), parent=root)
    for o in (b1, b2):
        ML.hide_from_shadows(o)
    if face_cam is not None:
        c = root.constraints.new("COPY_ROTATION")
        c.target = face_cam
    return root


def pop_in(root, frame, final_scale=1.0):
    """4-frame scale overshoot 0 -> 1.08 -> 1.0 (hidden before `frame`)."""
    s = final_scale
    for fr, k in ((1, 0.0), (max(1, frame - 1), 0.0), (frame + 3, 1.08), (frame + 5, 1.0)):
        root.scale = (s * k, s * k, s * k)
        root.keyframe_insert("scale", frame=fr)
    root.scale = (s, s, s)


def hud_pill(cam, name, text, border_rgb, pop_frame, y_frac=0.30, dist=1.0, width_frac=0.62):
    """Top-center HUD badge parented to the shot camera, sized from the lens."""
    vis_h = visible_height(dist, cam.data.lens)
    vis_w = vis_h * 9.0 / 16.0
    root = make_badge(name, text, cam, (0.0, vis_h * y_frac, -dist), vis_w * width_frac, vis_h * 0.055, border_rgb)
    pop_in(root, pop_frame)
    return root


def burn_captions(shots):
    """Camera-locked bold white captions with black offset outline; `shots` = [(cam, f_start, f_end)]."""
    white = ML.mat_emission("Cap_White", (1.0, 1.0, 1.0, 1.0), 2.0)
    black = ML.mat_emission("Cap_Black", (0.0, 0.0, 0.0, 1.0), 0.0)
    for i, (a, b, txt) in enumerate(CAPTIONS):
        fa = int(round(a * FPS)) + 1
        fb = int(round(b * FPS))
        cam = next((c for c, s0, s1 in shots if s0 <= fa <= s1), shots[0][0])
        vis_h = visible_height(1.0, cam.data.lens)
        size = vis_h * 0.045
        y = -0.20 * vis_h
        outline = make_text(f"Cap_{i}_Outline", txt, size, black, (size * 0.06, y - size * 0.06, -1.0 - 0.002), cam)
        main = make_text(f"Cap_{i}", txt, size, white, (0.0, y, -1.0), cam)
        for o in (outline, main):
            set_visibility_window(o, fa, fb)
