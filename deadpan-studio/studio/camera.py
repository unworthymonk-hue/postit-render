"""Shot presets, camera moves and burned-in captions."""
import math
import os

import bpy
from mathutils import Vector

from . import core
from .config import CAPTION

PRESETS = ("hero_close", "hero_medium", "monster_close", "monster_low", "two", "wide", "ots_hero", "high")
CAPTION_DIST = 0.6
LOW_H, LOW_Z = 1.2, 0.14        # monster_low: framing height (x close-up height) and camera height


def _front(deg):
    r = math.radians(deg)
    return Vector((math.sin(r), -math.cos(r), 0))


def frame_shot(preset, hero, monster, paddle_up=False):
    """Returns (look-at point, camera position, lens in mm)."""
    h, m = hero.face_rest(), monster.face_rest()
    mid = (h + m) / 2
    m_close = core.xf(monster.pos, monster.yaw, (0, -0.25, monster.close_z))

    def place(target, direction, lens, height, lift=0.0):
        return target, target + direction * (height * lens / 32) + Vector((0, 0, lift)), lens

    if preset == "hero_close":
        return place(h + Vector((0, 0, -0.07)), _front(hero.yaw * 0.6), 55, 0.98, 0.03)
    if preset == "hero_medium":
        return place(Vector((h.x - 0.08, h.y, 0.80)), _front(hero.yaw * 0.4), 40, 2.05, 0.1)
    if preset == "monster_close":
        return place(m_close, _front(monster.yaw * 0.7), 55, monster.close_h)
    if preset == "monster_low":
        target, pos, lens = place(m_close + Vector((0, 0, 0.1)), _front(monster.yaw * 0.5), 32, monster.close_h * LOW_H)
        pos.z = LOW_Z
        return target, pos, lens
    if preset == "two":
        left, right = hero.pos.x - (0.52 if paddle_up else 0.36), monster.pos.x + 0.46   # paddle and claws
        height = max(2.9, (right - left) * 1.06 / 0.5625, (monster.top + 0.15 - 0.6) / 0.44)
        return place(Vector(((left + right) / 2, mid.y, 0.6)), _front(0), 40, height, 0.15)
    if preset == "wide":
        return place(Vector((0.05, 0.3, 0.85)), _front(-8), 32, max(4.8, (monster.top + 0.2 - 0.85) / 0.44), 0.3)
    if preset == "ots_hero":
        away = Vector((h.x - m.x, h.y - m.y, 0)).normalized()
        pos = h + away * 0.8 + Vector((0, -0.6, 0.22))
        lens = max(24.0, min(55.0, (pos - m_close).length * 32 / (monster.close_h * 1.05)))   # fit the whole face
        return m_close, pos, lens
    if preset == "high":
        target = Vector((mid.x, mid.y, 0.7))
        return target, target + Vector((0, -3.2, 2.2)), 35
    raise ValueError(f"unknown camera '{preset}'. Choose from: {', '.join(PRESETS)}")


def make(index, shot, hero, monster, first, last, shake_frames, rng, paddle_up=False):
    target, pos, lens = frame_shot(shot["camera"], hero, monster, paddle_up)
    data = bpy.data.cameras.new(f"shot{index + 1:02d}_{shot['camera']}")
    data.lens, data.sensor_fit, data.sensor_height, data.clip_start = lens, "VERTICAL", 32, 0.05
    cam = bpy.data.objects.new(data.name, data)
    core.link(cam, tag="cameras")
    cam.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
    push = float(shot.get("push", 1.08))
    for f in range(first, last + 1):          # one key per frame: exact whatever the curve type
        k = (f - first) / max(1, last - first)
        p = target + (pos - target) * (push + (1 - push) * k)
        if any(s <= f < s + 10 for s in shake_frames):
            p = p + Vector((rng.uniform(-1, 1), 0, rng.uniform(-1, 1))) * 0.022
        cam.location = p
        cam.keyframe_insert("location", frame=f)
    return cam, pos


# ------------------------------------------------------------------ captions
def _font():
    for path in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf",
                 "/System/Library/Fonts/Supplemental/Arial Black.ttf",
                 "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(path):
            return bpy.data.fonts.load(path)
    return None


def parse_marked(text):
    """'Insert *SOUL*' -> words as [(char, is_red), ...]"""
    red, words, cur = False, [], []
    for ch in text:
        if ch == "*":
            red = not red
        elif ch.isspace():
            if cur:
                words.append(cur)
                cur = []
        else:
            cur.append((ch, red))
    return words + ([cur] if cur else [])


def chunk(words, max_chars=22, max_words=4):
    out, cur, size = [], [], 0
    for w in words:
        if cur and (size + 1 + len(w) > max_chars or len(cur) >= max_words):
            out.append(cur)
            cur, size = [], 0
        cur.append(w)
        size += len(w) + (1 if size else 0)
    return out + ([cur] if cur else [])


def layout(words):
    plain = ["".join(c for c, _ in w) for w in words]
    split = None
    if len(" ".join(plain)) > 13 and len(words) > 1:
        split = min(range(1, len(words)), key=lambda k: abs(len(" ".join(plain[:k])) - len(" ".join(plain[k:]))))
    string, flags = "", []
    for i, w in enumerate(words):
        if i:
            string += "\n" if i == split else " "
            flags.append(False)
        for ch, red in w:
            string += ch
            flags.append(red)
    return string, flags


def captions(tl, lines, shots, cams, total):
    font = _font()
    mats = dict(white=core.flat(CAPTION["white"]), red=core.flat(CAPTION["red"]), edge=core.flat(CAPTION["edge"]))
    for n, line in enumerate(lines):
        limit = lines[n + 1]["start"] if n + 1 < len(lines) else total
        end = min(line["end"] + 0.2, limit)
        groups = chunk(parse_marked(line["text"]))
        weights = [sum(len(w) for w in g) + 2 for g in groups]
        t = line["start"]
        for j, group in enumerate(groups):
            t2 = end if j == len(groups) - 1 else t + (line["end"] - line["start"]) * weights[j] / sum(weights)
            string, flags = layout(group)
            for shot, cam in zip(shots, cams):
                a, b = max(t, shot["start"]), min(t2, shot["end"])
                if b - a >= 0.05:
                    _caption(tl, cam, string, flags, a, b, font, mats)
            t = t2


def _caption(tl, cam, string, flags, a, b, font, mats):
    frame_h = 2 * CAPTION_DIST * math.tan(math.atan(16 / cam.data.lens))
    size, y = CAPTION["size"] * frame_h, CAPTION["height"] * frame_h
    reach = size * 0.06
    for k in range(9):                       # 8 black copies around one white one = a clean outline
        edge = k < 8
        dx, dy = (reach * math.cos(math.pi / 4 * k), reach * math.sin(math.pi / 4 * k)) if edge else (0, 0)
        ob = core.text("caption", string, size, mats["edge"] if edge else mats["white"], cam,
                       (dx, y + dy, -CAPTION_DIST - (0.001 if edge else 0)), font=font, tag="captions")
        ob.data.space_line = 1.1
        if not edge:
            ob.data.materials.append(mats["red"])
            for i, red in enumerate(flags):
                ob.data.body_format[i].material_index = 1 if red else 0
        core.hide(ob)
        tl.show(ob, True, a)
        tl.show(ob, False, b)
