"""Original monsters. Copy one of these classes to add your own (see guides/extending.md)."""
import math

from mathutils import Vector

from . import config as C
from . import core, face, roster

LEANS = {"neutral": (0, 0), "lean_in": (0.16, -0.10), "lean_back": (-0.12, 0.05), "slump": (0.08, 0.06)}
POSES = {   # shoulder swing, shoulder spread (None = rest), elbow swing, elbow spread
    "rest": (0.0, None, 0.0, 0.0), "throw_up": (-0.2, 2.2, 0.0, 0.6),
    "reach": (-1.45, 0.25, -0.2, 0.0), "slump": (-0.12, 0.08, -0.5, 0.0)}


class Monster:
    kind = ""
    home = ((0.6, 0.14, 0.0), -24)      # floor position and turn (degrees)
    base_z = 0.15                       # height of the body pivot
    face_local = (0, -0.3, 1.2)         # eyes, in body space
    close_z, close_h = 0.7, 1.8         # close-up framing: centre height and visible height
    rest_spread = 0.2

    def __init__(self, tl):
        self.tl = tl
        core.owner("monster")
        pos, self.yaw = self.home
        self.pos = Vector(pos)
        self.root = core.empty("CTRL_monster", loc=pos)
        self.root.rotation_euler.z = math.radians(self.yaw)
        self.body = core.empty("CTRL_body", self.root, (0, 0, self.base_z))
        self.arms = {}
        self.build()
        self.face_empty = core.empty("monster_face", self.body, self.face_local)

    def shadow(self, sx, sy):
        core.card("monster_shadow", core.halo("#000000", 0.6, 1.1, 0.0), (0, 0, 0.016), (sx, 1, sy),
                  (math.radians(-90), 0, 0), self.root)

    def add_arm(self, s, shoulder, upper, fore, r, mat, claw):
        tag = "R" if s < 0 else "L"
        sh = core.empty("CTRL_arm_" + tag, self.body, shoulder)
        sh.rotation_euler = (0, -s * self.rest_spread, 0)
        core.mesh("m_upper", core.capsule(r, upper), mat, sh, line=C.OUTLINE)
        el = core.empty("CTRL_fore_" + tag, sh, (0, 0, -upper))
        core.mesh("m_fore", core.capsule(r * 0.9, fore), mat, el, line=C.OUTLINE)
        core.mesh("m_hand", core.superellipsoid(r * 1.5, r * 1.2, r * 1.5), mat, el, (0, 0, -fore), line=C.OUTLINE)
        for i in (-1, 0, 1):
            pts = [(i * r * 0.8, 0, -fore - r), (i * r * 1.5, -r * 0.5, -fore - r * 2.3),
                   (i * r * 1.3, -r * 1.7, -fore - r * 3.1)]
            core.mesh("m_claw", core.tube(pts, [r * 0.5, r * 0.36, r * 0.07], 8), claw, el, line=0.005)
        self.arms[s] = (sh, el)

    # -------------------------------------------------------------- acting
    def face_rest(self):
        return core.xf(self.pos, self.yaw, Vector((0, 0, self.base_z)) + Vector(self.face_local))

    def pose(self, name, t, ease=0.22):
        swing, spread, e_swing, e_spread = POSES[name]
        spread = self.rest_spread if spread is None else spread
        for s, (sh, el) in self.arms.items():
            for node, values in ((sh, (swing, -s * spread)), (el, (e_swing, -s * e_spread))):
                for index, value in enumerate(values):
                    self.tl.key(node, "rotation_euler", value, t, ease, index)

    def lean(self, name, t, ease=0.3):
        for index, value in enumerate(LEANS[name]):
            self.tl.key(self.body, "rotation_euler", value, t, ease, index)

    def shake(self, t):
        for i in range(8):
            self.tl.key(self.body, "location", 0.025 if i % 2 else -0.025, t + i * 0.05, 0.03, 0)
        self.tl.key(self.body, "location", 0.0, t + 0.42, 0.04, 0)

    def do(self, action, t, ctx, value=None):
        if action == "neutral":
            self.lean("neutral", t)
            self.pose("rest", t)
            self.eyes("awake", t)
        elif action in ("lean_in", "lean_back"):
            self.lean(action, t)
        elif action in ("throw_up", "reach"):
            self.pose(action, t)
        elif action == "arms_rest":
            self.pose("rest", t)
        elif action == "slump":
            self.pose("slump", t, 0.5)
            self.lean("slump", t, 0.5)
            self.eyes("sad", t)
        elif action == "shake":
            self.shake(t)
        elif action == "wake":
            for dt, glow in ((0, 0.05), (0.08, 1.6), (0.16, 0.1), (0.24, 1.4)):
                self.tl.key(self.glow, "default_value", glow, t + dt, 0.02)
            self.eyes("awake", t + 0.32)
        elif action in self.MOODS:
            self.eyes(action, t)
        else:
            raise ValueError(f"unknown monster action '{action}' (see guides/acting.md)")

    def talk(self, samples, end):
        for t, level, _ in samples:
            self.mouth(level, t)
        self.mouth(0.0, end)


class Vendor(Monster):
    """A vending machine with opinions. Its glass front is a real light on the scene."""
    kind = "VENDOR"
    home = ((0.52, 0.14, 0.0), -24)
    base_z = 0.15
    face_local = (0, -0.3, 1.24)
    close_z, close_h = 0.72, 1.85
    top = 1.65
    rest_spread = 0.22
    MOODS = {"awake": (1.15, 0.06, 0.0), "sleep": (0.05, 0.205, 0.0),
             "angry": (1.6, 0.115, 0.42), "sad": (0.45, 0.115, -0.35)}

    def build(self):
        self.shadow(0.62, 0.42)
        B = self.body
        shell, dark = core.toon("#8F2F3C", rim=1.2), core.toon("#231C2C", rim=0.8)
        panel, tooth = core.flat("#1C1626"), core.toon("#F3EFE2")
        for s in (-1, 1):
            core.mesh("v_leg", core.capsule(0.075, 0.07), dark, self.root, (s * 0.2, 0, 0.17), line=C.OUTLINE)
            core.mesh("v_foot", core.superellipsoid(0.11, 0.15, 0.055, 3), dark, self.root,
                      (s * 0.2, -0.04, 0.055), line=C.OUTLINE)
        core.mesh("v_shell", core.superellipsoid(0.40, 0.26, 0.72, 8, 48, 36), shell, B, (0, 0, 0.73), line=0.01)
        core.mesh("v_sign", core.box(0.66, 0.02, 0.26), panel, B, (0, -0.265, 1.24), smooth=False)
        self.eye_mat = core.flat("#FFE45C", 1.15, unique=True)
        self.glow = core.strength_of(self.eye_mat)
        self.lids, self.brows = [], []
        for s in (-1, 1):
            core.mesh("v_eye", core.disc(0.068, 0.016), self.eye_mat, B, (s * 0.15, -0.284, 1.24))
            core.mesh("v_pupil", core.disc(0.024, 0.006), core.flat(C.INK), B, (s * 0.15 - 0.016, -0.296, 1.236))
            lid = core.mesh("v_lid", core.box(0.17, 0.012, 1.0), panel, B, (s * 0.15, -0.3, 1.345), smooth=False)
            lid.scale.z = 0.06
            self.lids.append(lid)
            self.brows.append(core.mesh("v_brow", core.box(0.17, 0.014, 0.032), core.flat("#FFB13B"), B,
                                        (s * 0.15, -0.31, 1.405), smooth=False))
        core.text("v_label", "SNACKS", 0.1, core.flat("#FFD9A0"), B, (0, -0.28, 1.05), (math.radians(90), 0, 0))
        core.mesh("v_window", core.box(0.46, 0.02, 0.44), core.flat("#17283F"), B, (-0.09, -0.262, 0.72),
                  smooth=False)
        palette = ("#F2C14E", "#5FC2BA", "#E86A92", "#9BD16B")
        for row in range(3):
            for col in range(4):
                core.mesh("v_snack", core.box(0.07, 0.018, 0.088), core.flat(palette[(row + col) % 4], 0.9), B,
                          (-0.25 + col * 0.107, -0.279, 0.585 + row * 0.135), smooth=False)
            core.mesh("v_shelf", core.box(0.44, 0.012, 0.012), core.flat("#6F7A92"), B,
                      (-0.09, -0.279, 0.535 + row * 0.135), smooth=False)
        core.card("v_glow", core.halo("#9FE8FF", 0.2), (-0.09, -0.30, 0.72), (0.4, 1, 0.4), parent=B)
        core.mesh("v_keypad", core.box(0.13, 0.02, 0.38), core.toon("#59607A"), B, (0.255, -0.262, 0.74),
                  smooth=False)
        for i in range(6):
            core.mesh("v_button", core.disc(0.017, 0.01), core.flat("#E9E3C8"), B,
                      (0.23 + 0.05 * (i % 2), -0.278, 0.84 - 0.06 * (i // 2)))
        core.mesh("v_slot", core.box(0.07, 0.01, 0.014), core.flat(C.INK), B, (0.255, -0.275, 0.6), smooth=False)
        self.cavity = core.mesh("v_cavity", core.box(0.5, 0.016, 1.0), core.flat("#2A060C"), B, (0, -0.262, 0.31),
                                smooth=False)
        self.cavity.scale.z = 0.07
        core.mesh("v_lip", core.superellipsoid(0.27, 0.035, 0.025, 4), dark, B, (0, -0.272, 0.358), line=0.006)
        self.jaw = core.empty("CTRL_jaw", B, (0, -0.285, 0.25))
        core.mesh("v_jaw", core.superellipsoid(0.27, 0.045, 0.032, 4), dark, self.jaw, (0, 0, -0.01), line=0.006)
        for i in range(7):
            x = -0.2 + i * 0.0667
            core.mesh("v_fang", core.tube([(x, -0.292, 0.346), (x, -0.298, 0.29)], [0.027, 0.003], 8), tooth, B,
                      line=0.004)
            core.mesh("v_tooth", core.tube([(x, -0.01, 0.0), (x, -0.014, 0.055)], [0.024, 0.003], 8), tooth,
                      self.jaw, line=0.004)
        for s in (-1, 1):
            self.add_arm(s, (s * 0.43, 0, 0.82), 0.30, 0.28, 0.045, dark, core.toon("#D9D2E8"))
        core.light("POINT", "v_front", "#BFE6FF", 16, B, (0, -0.62, 0.75))

    def eyes(self, mood, t):
        glow, lid, tilt = self.MOODS[mood]
        self.tl.key(self.glow, "default_value", glow, t, 0.12)
        for ob in self.lids:
            self.tl.key(ob, "scale", lid, t, 0.12, 2)
            self.tl.key(ob, "location", 1.375 - lid / 2, t, 0.12, 2)
        for s, ob in zip((-1, 1), self.brows):
            self.tl.key(ob, "rotation_euler", -s * tilt, t, 0.12, 1)

    def mouth(self, level, t):
        z = 0.25 - 0.12 * level
        h = 0.345 - (z + 0.03)
        self.tl.key(self.jaw, "location", z, t, 0.05, 2)
        self.tl.key(self.cavity, "scale", h, t, 0.05, 2)
        self.tl.key(self.cavity, "location", 0.345 - h / 2, t, 0.05, 2)

    def face_points(self, depsgraph):
        m = self.body.evaluated_get(depsgraph).matrix_world
        return [m @ Vector(p) for p in ((-0.15, -0.32, 1.24), (0.15, -0.32, 1.24), (0, -0.34, 0.28))]

    def idle(self, total, rng):
        t, sign = 0.0, 1
        while t < total:
            self.tl.key(self.body, "rotation_euler", 0.018 * sign, t, 1.1, 2)
            t, sign = t + 1.2, -sign


class Creature(Monster):
    """A configurable monster: body, head, eyes, crown, arms and teeth all come from a spec (studio/roster.py)."""
    home = ((0.52, 0.14, 0.0), -24)
    MOODS = {"awake": 0, "sleep": 1, "angry": 2, "sad": 3}
    LIDS = {"closed": (1.02, 0.0), "angry": (0.45, 0.9), "sad": (0.45, -0.9)}
    GLOW = {"awake": 1.3, "sleep": 0.05, "angry": 1.9, "sad": 0.5}

    def __init__(self, tl, name):
        self.name, self.spec = name, roster.spec_for(name)
        self.kind = name.upper()
        k = self.k = self.spec["scale"]
        self.ta, self.tb, self.tc = (v * k for v in self.spec["torso"])
        self.ha, self.hb, self.hc = (v * k for v in self.spec["head"])
        self.hip = self.spec["legs"] * k + 0.08 * k
        self.base_z = self.hip - 0.01 * k
        self.head_pivot = 2 * self.tc - 0.04 * k
        self.head_cz = self.hc - 0.02 * k
        self.rest_spread = 0.16
        self.eye_z, self.mouth_z0 = 0.1 * self.hc, -0.475 * self.hc          # relative to the head centre
        centre = self.base_z + self.head_pivot + self.head_cz
        eyes_z, mouth_z = centre + self.eye_z, centre + self.mouth_z0
        self.face_local = (0, -self.hb * 1.1, self.head_pivot + self.head_cz + self.eye_z)
        self.top = centre + self.hc * (1 + {"horns": 0.75, "antennae": 1.8}.get(self.spec["crown"], 0.0))
        self.close_h = max(1.1, (eyes_z - mouth_z) / 0.52)                   # keeps eyes and mouth inside the caption-safe area
        self.close_z = min((eyes_z + mouth_z) / 2, mouth_z + 0.145 * self.close_h)
        super().__init__(tl)

    def _eyes(self):
        s, ha, hc, e, z = self.spec, self.ha, self.hc, self.spec["eye_size"], self.eye_z
        if s["eyes"] == 1:
            return [(0.0, z, 0.46 * ha * e, 0.4 * hc * e)]
        two = [(sx * 0.354 * ha, z, 0.23 * ha * e, 0.2 * hc * e) for sx in (-1, 1)]
        return two if s["eyes"] == 2 else two + [(0.0, z + 0.62 * hc, 0.15 * ha * e, 0.13 * hc * e)]

    def _crown(self, skin, claw):
        kind, k, ha, hb, hc, cz = self.spec["crown"], self.k, self.ha, self.hb, self.hc, self.head_cz
        for s in (-1, 1):
            if kind == "horns":
                pts = [(s * 0.54 * ha, 0, cz + 0.75 * hc), (s * 0.83 * ha, 0, cz + 1.25 * hc),
                       (s * 0.79 * ha, -0.15 * ha, cz + 1.7 * hc)]
                core.mesh("c_horn", core.tube(pts, [0.045 * k, 0.03 * k, 0.006 * k], 8), claw, self.head, line=0.005)
            elif kind == "antennae":
                pts = [(s * 0.3 * ha, 0, cz + 0.9 * hc), (s * 0.5 * ha, 0.05 * ha, cz + 1.9 * hc),
                       (s * 0.35 * ha, -0.1 * ha, cz + 2.7 * hc)]
                core.mesh("c_antenna", core.tube(pts, [0.016 * k, 0.012 * k, 0.008 * k], 8), claw, self.head, line=0.004)
                core.mesh("c_bulb", core.superellipsoid(0.03 * k, 0.03 * k, 0.03 * k), self.eye_mat, self.head, pts[-1])
            elif kind == "ears":
                ear = core.mesh("c_ear", core.superellipsoid(0.5 * ha, 0.09 * ha, 0.85 * hc), skin, self.head,
                                (s * 1.18 * ha, 0.1 * hb, cz + 0.2 * hc), line=C.OUTLINE)
                ear.rotation_euler.z = s * 0.55

    def build(self):
        s, k, ta, tb, tc, ha, hb, hc = self.spec, self.k, self.ta, self.tb, self.tc, self.ha, self.hb, self.hc
        self.shadow(2.1 * ta, 2.0 * tb)
        B = self.body
        skin, claw, ink = core.toon(s["skin"], rim=s["rim"]), core.toon(s["claw"]), core.flat(C.INK)
        self.eye_mat = core.flat(s["glow"], 1.3, unique=True)
        self.glow_socket = core.strength_of(self.eye_mat)
        for side in (-1, 1):
            core.mesh("c_leg", core.capsule(0.045 * k, s["legs"] * k), skin, self.root, (side * 0.55 * ta, 0, self.hip),
                      line=C.OUTLINE)
            core.mesh("c_foot", core.superellipsoid(0.07 * k, 0.12 * k, 0.035 * k, 3), skin, self.root,
                      (side * 0.55 * ta, -0.04 * k, 0.035 * k), line=C.OUTLINE)
        core.mesh("c_torso", core.superellipsoid(ta, tb, tc, 2.4), skin, B, (0, 0, tc - 0.04 * k), line=C.OUTLINE)
        self.head = core.empty("CTRL_head", B, (0, 0, self.head_pivot))
        core.mesh("c_head", core.superellipsoid(ha, hb, hc, 2.3, 44, 30), skin, self.head, (0, 0, self.head_cz),
                  line=C.OUTLINE)
        self._crown(skin, claw)
        surf = face.Surface(ha, hb, hc, 2.3, (0, 0, self.head_cz))
        self.lid_keys = {name: [] for name in self.LIDS}
        for cx, cz, rx, rz in self._eyes():
            core.mesh("c_eye", surf.patch(face.ellipse(cx, cz, rx, rz), 0.004), self.eye_mat, self.head)
            prx, prz, shift = (0.16 * rx, 0.8 * rz, -0.18 * rx) if s["pupil"] == "slit" else (0.45 * rx, 0.6 * rz, -0.15 * rx)
            core.mesh("c_pupil", surf.patch(face.ellipse(cx + shift, cz, prx, prz, 14), 0.006, 3), ink, self.head)
            kw = dict(cz=cz, rx=rx, rz=rz, side=-1 if cx < 0 else 1)
            lid = core.mesh("c_lid", surf.grid(face.lid_rows(cx, 0.0, **kw), 0.008), skin, self.head)
            for name, (amount, slant) in self.LIDS.items():
                self.lid_keys[name].append(face.add_shape(
                    lid, name, surf.grid(face.lid_rows(cx, amount, slant=slant if cx else 0.0, **kw), 0.008)[0]))
        tooth, z0, tip = core.flat("#F4F0E4"), self.mouth_z0, s["teeth"] * k

        def teeth(half, top, bottom, length):
            if length <= 0:
                return []
            xs = [-half + 2 * half * i / 12 for i in range(13)]
            up = surf.grid([[(x, top) for x in xs], [(x, top - (length if i % 2 else 0.004 * k)) for i, x in enumerate(xs)]], 0.0075)
            low = surf.grid([[(x, bottom + (length if i % 2 else 0.004 * k)) for i, x in enumerate(xs)], [(x, bottom) for x in xs]], 0.0075)
            return [core.mesh("c_up", up, tooth, self.head), core.mesh("c_low", low, tooth, self.head)]

        zig = [((-0.5 + i / 12) * ha, z0 + (0.06 if i % 2 else -0.02) * hc) for i in range(13)]
        w = 0.03 * hc
        self.mouths = {
            "closed": [core.mesh("c_grin", surf.grid([[(x, z + w) for x, z in zig], [(x, z - w) for x, z in zig]], 0.005),
                                 tooth, self.head)],
            "open": [core.mesh("c_gap", surf.patch(face.ellipse(0, z0 - 0.06 * hc, 0.417 * ha, 0.225 * hc), 0.005), ink,
                               self.head)] + teeth(0.354 * ha, z0 + 0.14 * hc, z0 - 0.26 * hc, tip),
            "wide": [core.mesh("c_gap", surf.patch(face.ellipse(0, z0 - 0.1 * hc, 0.54 * ha, 0.34 * hc), 0.005), ink,
                               self.head)] + teeth(0.458 * ha, z0 + 0.22 * hc, z0 - 0.43 * hc, tip * 1.25)}
        for name, obs in self.mouths.items():
            for ob in obs:
                core.hide(ob, name != "closed")
        for side in (-1, 1):
            self.add_arm(side, (side * (ta + 0.03 * k), 0, 2 * tc - 0.18 * k), s["arm"][0] * k, s["arm"][1] * k,
                         s["arm"][2] * k, skin, claw)
        core.light("POINT", "c_glow", s["light"], 6 * k * k, B, (0, -0.5 * k, 2.1 * tc))

    @property
    def glow(self):
        return self.glow_socket

    def eyes(self, mood, t):
        self.tl.key(self.glow_socket, "default_value", self.GLOW[mood], t, 0.12)
        shown = {"sleep": "closed", "angry": "angry", "sad": "sad"}.get(mood)
        for name, keys in self.lid_keys.items():
            for key in keys:
                self.tl.key(key, "value", 1.0 if name == shown else 0.0, t, 0.12)

    def mouth(self, level, t):
        name = "closed" if level < 0.15 else "open" if level < 0.6 else "wide"
        for key, obs in self.mouths.items():
            for ob in obs:
                self.tl.show(ob, key == name, t)

    def face_points(self, depsgraph):
        m = self.head.evaluated_get(depsgraph).matrix_world
        ex, y, z = (0.354 if self.spec["eyes"] > 1 else 0.06) * self.ha, -self.hb * 1.15, self.head_cz + self.eye_z
        return [m @ Vector(p) for p in ((-ex, y, z), (ex, y, z), (0, y, self.head_cz + self.mouth_z0))]

    def idle(self, total, rng):
        t, up = 0.0, True
        while t < total:
            self.tl.key(self.body, "location", self.base_z + (0.01 * self.k if up else 0.0), t, 1.0, 2)
            t, up = t + 1.1, not up


def make(name, tl):
    return Vendor(tl) if name.lower() == "vendor" else Creature(tl, name)
