"""Original monsters. Copy one of these classes to add your own (see guides/extending.md)."""
import math

from mathutils import Vector

from . import config as C
from . import core, face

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


class Shade(Monster):
    """A tall shadow with a too-wide grin."""
    kind = "SHADE"
    home = ((0.52, 0.14, 0.0), -24)
    base_z = 0.52
    face_local = (0, -0.22, 0.98)
    close_z, close_h = 1.42, 1.1
    rest_spread = 0.16
    MOODS = {"awake": 0, "sleep": 1, "angry": 2, "sad": 3}
    LIDS = {"closed": (1.02, 0.0), "angry": (0.45, 0.9), "sad": (0.45, -0.9)}
    GLOW = {"awake": 1.3, "sleep": 0.05, "angry": 1.9, "sad": 0.5}

    def build(self):
        self.shadow(0.42, 0.3)
        B = self.body
        skin, claw = core.toon("#2B2242", rim=1.7), core.toon("#DAD3EA")
        for s in (-1, 1):
            core.mesh("s_leg", core.capsule(0.045, 0.45), skin, self.root, (s * 0.11, 0, 0.53), line=C.OUTLINE)
            core.mesh("s_foot", core.superellipsoid(0.07, 0.12, 0.035, 3), skin, self.root,
                      (s * 0.11, -0.04, 0.035), line=C.OUTLINE)
        core.mesh("s_torso", core.superellipsoid(0.2, 0.15, 0.42, 2.4), skin, B, (0, 0, 0.38), line=C.OUTLINE)
        self.head = core.empty("CTRL_head", B, (0, 0, 0.8))
        hc = 0.18
        core.mesh("s_head", core.superellipsoid(0.24, 0.2, 0.2, 2.3, 44, 30), skin, self.head, (0, 0, hc),
                  line=C.OUTLINE)
        for s in (-1, 1):
            core.mesh("s_horn", core.tube([(s * 0.13, 0, hc + 0.15), (s * 0.2, 0, hc + 0.25),
                                           (s * 0.19, -0.03, hc + 0.34)], [0.045, 0.03, 0.006], 8), claw,
                      self.head, line=0.005)
        surf = face.Surface(0.24, 0.2, 0.2, 2.3, (0, 0, hc))
        self.eye_mat = core.flat("#F7F2A6", 1.3, unique=True)
        self.glow_socket = core.strength_of(self.eye_mat)
        self.lid_keys = {k: [] for k in self.LIDS}
        ink = core.flat(C.INK)
        for s in (-1, 1):
            cx, kw = s * 0.085, dict(cz=0.02, rx=0.055, rz=0.04, side=s)
            core.mesh("s_eye", surf.patch(face.ellipse(cx, 0.02, 0.055, 0.04), 0.004), self.eye_mat, self.head)
            core.mesh("s_slit", surf.patch(face.ellipse(cx - 0.01, 0.02, 0.009, 0.032, 14), 0.006, 3), ink,
                      self.head)
            lid = core.mesh("s_lid", surf.grid(face.lid_rows(cx, 0.0, **kw), 0.008), skin, self.head)
            for name, (amount, slant) in self.LIDS.items():
                self.lid_keys[name].append(face.add_shape(
                    lid, name, surf.grid(face.lid_rows(cx, amount, slant=slant, **kw), 0.008)[0]))
        tooth = core.flat("#F4F0E4")
        z0 = -0.095

        def teeth(half, top, bottom, tip):
            xs = [-half + 2 * half * i / 12 for i in range(13)]
            up = surf.grid([[(x, top) for x in xs], [(x, top - (tip if i % 2 else 0.004)) for i, x in enumerate(xs)]], 0.0075)
            low = surf.grid([[(x, bottom + (tip if i % 2 else 0.004)) for i, x in enumerate(xs)], [(x, bottom) for x in xs]], 0.0075)
            return [core.mesh("s_up", up, tooth, self.head), core.mesh("s_low", low, tooth, self.head)]

        zig = [(x / 1000, z0 + (0.012 if i % 2 else -0.004)) for i, x in enumerate(range(-120, 121, 20))]
        self.mouths = {
            "closed": [core.mesh("s_grin", surf.grid([[(x, z + 0.006) for x, z in zig], [(x, z - 0.006) for x, z in zig]], 0.005),
                                 tooth, self.head)],
            "open": [core.mesh("s_gap", surf.patch(face.ellipse(0, z0 - 0.012, 0.1, 0.045), 0.005), ink, self.head)]
                    + teeth(0.085, z0 + 0.028, z0 - 0.052, 0.024),
            "wide": [core.mesh("s_gap", surf.patch(face.ellipse(0, z0 - 0.02, 0.13, 0.068), 0.005), ink, self.head)]
                    + teeth(0.11, z0 + 0.044, z0 - 0.086, 0.03)}
        for name, obs in self.mouths.items():
            for ob in obs:
                core.hide(ob, name != "closed")
        for s in (-1, 1):
            self.add_arm(s, (s * 0.23, 0, 0.66), 0.40, 0.38, 0.034, skin, claw)
        core.light("POINT", "s_glow", "#B58CFF", 6, B, (0, -0.5, 0.9))

    def eyes(self, mood, t):
        self.tl.key(self.glow_socket, "default_value", self.GLOW[mood], t, 0.12)
        shown = {"sleep": "closed", "angry": "angry", "sad": "sad"}.get(mood)
        for name, keys in self.lid_keys.items():
            for k in keys:
                self.tl.key(k, "value", 1.0 if name == shown else 0.0, t, 0.12)

    @property
    def glow(self):
        return self.glow_socket

    def mouth(self, level, t):
        name = "closed" if level < 0.15 else "open" if level < 0.6 else "wide"
        for key, obs in self.mouths.items():
            for ob in obs:
                self.tl.show(ob, key == name, t)

    def face_points(self, depsgraph):
        m = self.head.evaluated_get(depsgraph).matrix_world
        return [m @ Vector(p) for p in ((-0.085, -0.23, 0.2), (0.085, -0.23, 0.2), (0, -0.23, 0.085))]

    def idle(self, total, rng):
        t, up = 0.0, True
        while t < total:
            self.tl.key(self.body, "location", self.base_z + (0.01 if up else 0.0), t, 1.0, 2)
            t, up = t + 1.1, not up


MONSTERS = {"vendor": Vendor, "shade": Shade}
