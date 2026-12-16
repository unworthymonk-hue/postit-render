"""Wren, the original hero: a posable rig built from simple shapes."""
import math

from mathutils import Vector

from . import config as C
from . import core, face
from .config import WREN as P

HA, HB, HC, HN = 0.22, 0.19, 0.18, 2.7      # head half-sizes and corner softness
HEAD_Z = 1.06                               # head centre above the floor
UPPER = FORE = 0.17                         # arm segment lengths

ARM_POSES = {      # side -1 is Wren's right hand (screen left); targets are in hip space
    "shrug": {-1: ((-0.44, -0.08, 0.24), (-1, 0, -1)), 1: ((0.44, -0.08, 0.24), (1, 0, -1))},
    "point": {1: ((0.52, -0.12, 0.34), (0, 0, -1))},
    "wave": {-1: ((-0.38, -0.1, 0.55), (-1, 0, 0))},
    "hands_on_hips": {-1: ((-0.18, -0.03, 0.07), (-1, 0, 0)), 1: ((0.18, -0.03, 0.07), (1, 0, 0))},
}


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def ring(a, b, c, n, z, grow, count=48):
    """A horizontal loop hugging a superellipsoid at height z."""
    a, b, c = a + grow, b + grow, c + grow
    k = max(1e-4, 1 - abs(z / c) ** n)
    pts = []
    for j in range(count):
        th = 2 * math.pi * j / count
        cs, sn = math.cos(th), math.sin(th)
        r = (k / (abs(cs / a) ** n + abs(sn / b) ** n)) ** (1 / n)
        pts.append((r * cs, r * sn, z))
    return pts


def hair_cap(a, b, c, n, front=0.112, back=-0.095, seg=56, rings=14):
    def point(th, phi):
        d = (math.cos(phi) * math.cos(th), math.cos(phi) * math.sin(th), math.sin(phi))
        r = (abs(d[0] / a) ** n + abs(d[1] / b) ** n + abs(d[2] / c) ** n) ** (-1 / n)
        return (d[0] * r, d[1] * r, d[2] * r)

    starts = []
    for j in range(seg):
        lo, hi = -math.pi / 2, math.pi / 2
        for _ in range(28):
            mid = (lo + hi) / 2
            _, y, z = point(2 * math.pi * j / seg, mid)
            if z > back + (front - back) * _clamp((1 - y / b) / 2, 0, 1):
                hi = mid
            else:
                lo = mid
        starts.append(hi)
    verts = [point(2 * math.pi * j / seg, starts[j] + (math.pi / 2 - starts[j]) * i / rings)
             for i in range(rings) for j in range(seg)]
    verts.append((0, 0, c))
    faces = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j)
             for i in range(rings - 1) for j in range(seg)]
    base = (rings - 1) * seg
    faces += [(base + j, base + (j + 1) % seg, len(verts) - 1) for j in range(seg)]
    return verts, faces


class Hero:
    kind = "WREN"

    def __init__(self, tl, pos=(-0.42, 0.0, 0.0), yaw=28):
        self.tl, self.pos, self.yaw = tl, Vector(pos), yaw
        self.mouth_log = [(0.0, "rest")]
        core.owner("hero")
        self.stage = core.empty("CTRL_hero_stage")      # slid off-screen during monster-only shots
        self.root = core.empty("CTRL_hero", self.stage, pos)
        self.root.rotation_euler.z = math.radians(yaw)
        core.card("hero_shadow", core.halo("#000000", 0.6, 1.1, 0.0), (0, 0, 0.016), (0.34, 1, 0.26),
                  (math.radians(-90), 0, 0), self.root)
        self._torso()
        self._head()
        self.arms = {s: self._arm(s) for s in (-1, 1)}
        self._legs()
        self._paddle()

    # -------------------------------------------------------------- building
    def _torso(self):
        self.hips = core.empty("CTRL_hips", self.root, (0, 0, 0.42))
        h = self.hips
        core.mesh("shorts", core.superellipsoid(0.155, 0.118, 0.085, 3), core.toon(P["shorts"], rim=0.8),
                  h, (0, 0, 0.01), line=C.OUTLINE)
        a, b, c, n, z = 0.19, 0.142, 0.205, 2.6, 0.21
        core.mesh("vest", core.superellipsoid(a, b, c, n), core.toon(P["vest"], rim=1.0), h, (0, 0, z),
                  line=C.OUTLINE)
        for q in (-0.10, 0.0, 0.10):
            core.mesh("quilt", core.tube(ring(a, b, c, n, q, 0.002), 0.0045, 6, closed=True),
                      core.toon(P["vest_line"]), h, (0, 0, z))
        zs = [-0.17 + 0.34 * i / 12 for i in range(13)]
        core.mesh("zip", core.tube([(0, -b * max(0, 1 - abs(q / c) ** n) ** (1 / n) - 0.006, q) for q in zs],
                                   0.006, 6), core.flat("#D9B46A"), h, (0, 0, z))
        self.neck = core.empty("CTRL_neck", h, (0, 0, 0.40))
        core.mesh("neck", core.capsule(0.05, 0.06), core.toon(P["skin"]), self.neck, (0, 0, 0.07), line=0.005)
        for cz, r, t in ((0.39, 0.112, 0.036), (0.425, 0.106, 0.030)):      # tall collar
            loop = [(r * math.cos(2 * math.pi * j / 36), 0.9 * r * math.sin(2 * math.pi * j / 36), cz)
                    for j in range(36)]
            core.mesh("collar", core.tube(loop, t, 10, closed=True), core.toon(P["vest"], rim=1.0), h,
                      line=0.005)

    def _head(self):
        self.head = core.empty("CTRL_head", self.neck, (0, 0, 0.06))
        h, cz = self.head, 0.18
        skin = core.toon(P["skin"], rim=0.9)
        core.mesh("head", core.superellipsoid(HA, HB, HC, HN, 48, 32), skin, h, (0, 0, cz), line=C.OUTLINE)
        for s in (-1, 1):
            core.mesh("ear", core.superellipsoid(0.026, 0.042, 0.048), skin, h, (s * 0.224, 0.012, cz - 0.01),
                      line=0.005)
        hair = core.toon(P["hair"], rim=1.1)
        core.mesh("hair", hair_cap(HA + 0.013, HB + 0.013, HC + 0.013, HN), hair, h, (0, 0, cz), line=C.OUTLINE)
        curl = [(0.0, -0.02, 0.18), (0.008, -0.06, 0.232), (0.036, -0.096, 0.254), (0.073, -0.113, 0.243),
                (0.098, -0.117, 0.214)]
        core.mesh("cowlick", core.tube([(x, y, z + cz) for x, y, z in curl],
                                       [0.033, 0.029, 0.021, 0.013, 0.005], 10), hair, h, line=0.006)
        self.face = face.Face(face.Surface(HA, HB, HC, HN, (0, 0, cz)), h)
        self._headlamp(cz)

    def _headlamp(self, cz):
        h, z = self.head, 0.13
        core.mesh("strap", core.tube([(x, y, q + cz) for x, y, q in ring(HA, HB, HC, HN, z, 0.022)],
                                     0.012, 8, closed=True), core.toon(P["strap"]), h)
        y = -HB * max(0, 1 - abs(z / HC) ** HN) ** (1 / HN)
        core.mesh("lamp_body", core.superellipsoid(0.056, 0.034, 0.04, 5), core.toon(P["lamp"], rim=1.0), h,
                  (0, y - 0.036, cz + z), line=0.005)
        self.lens_mat = core.flat("#FFF1CC", 0.45, unique=True)
        core.mesh("lens", core.disc(0.025, 0.012), self.lens_mat, h, (0, y - 0.073, cz + z), line=0.004)
        self.lamp_halo = core.card("lamp_halo", core.halo("#FFE3A6", 0.75), (0, y - 0.09, cz + z),
                                   (0.12, 1, 0.12), parent=h)
        core.hide(self.lamp_halo)
        self.lamp_point = core.light("POINT", "lamp_glow", "#FFD79A", 0.0, h, (0, y - 0.16, cz + z))
        self.lamp_spot = core.light("SPOT", "lamp_beam", "#FFE0AC", 0.0, h, (0, y - 0.11, cz + z), aim=(0, -1, 0))
        self.lamp_spot.data.spot_size = math.radians(42)
        self.lamp_spot.data.spot_blend = 0.6

    def aim_lamp_at(self, target):
        lock = self.lamp_spot.constraints.new("TRACK_TO")
        lock.target = target
        lock.track_axis, lock.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

    def _arm(self, s):
        tag = "R" if s < 0 else "L"
        sh = core.empty("CTRL_shoulder_" + tag, self.hips, (s * 0.2, 0, 0.33))
        sh.rotation_euler = (0, -s * 0.2, 0)
        sleeve, skin = core.toon(P["sleeve"], rim=0.9), core.toon(P["skin"], rim=0.9)
        core.mesh("upper_arm", core.capsule(0.05, UPPER), sleeve, sh, line=C.OUTLINE)
        el = core.empty("CTRL_elbow_" + tag, sh, (0, 0, -UPPER))
        core.mesh("forearm", core.capsule(0.044, FORE - 0.035), sleeve, el, line=C.OUTLINE)
        core.mesh("palm", core.superellipsoid(0.046, 0.036, 0.048), skin, el, (0, 0, -FORE), line=0.006)
        for dx in (-0.025, 0.0, 0.025):
            core.mesh("finger", core.capsule(0.015, 0.03), skin, el, (dx, -0.004, -FORE - 0.036), line=0.0045)
        thumb = core.mesh("thumb", core.capsule(0.016, 0.022), skin, el, (-s * 0.042, -0.012, -FORE + 0.004),
                          line=0.0045)
        thumb.rotation_euler = (0, s * 0.7, 0)
        return sh, el

    def _legs(self):
        for s in (-1, 1):
            hip = core.empty("CTRL_hip_" + ("R" if s < 0 else "L"), self.root, (s * 0.083, 0, 0.42))
            core.mesh("leg", core.capsule(0.05, 0.31), core.toon(P["skin"], rim=0.9), hip, line=C.OUTLINE)
            core.mesh("sock", core.capsule(0.056, 0.09), core.toon(P["sock"]), hip, (0, 0, -0.245), line=0.006)
            core.mesh("shoe", core.superellipsoid(0.07, 0.105, 0.048, 3), core.toon(P["shoe"], rim=1.2), hip,
                      (0, -0.028, -0.37), line=C.OUTLINE)
            core.mesh("reflector", core.box(0.075, 0.008, 0.017), core.flat(P["reflect"]), hip,
                      (0, -0.136, -0.368), smooth=False)

    def _paddle(self):
        self.paddle = core.empty("CTRL_paddle", self.root, (-0.36, -0.16, 0.99))
        loop = [(0.137 * math.cos(2 * math.pi * j / 40), 0, 0.137 * math.sin(2 * math.pi * j / 40))
                for j in range(40)]
        self.paddle_parts = [
            core.mesh("paddle_handle", core.capsule(0.022, 0.15), core.toon(P["paddle_rim"]), self.paddle,
                      (0, 0, -0.1), line=0.005),
            core.mesh("paddle_face", core.disc(0.135, 0.028), core.flat(P["paddle"]), self.paddle),
            core.mesh("paddle_rim", core.tube(loop, 0.018, 8, closed=True), core.toon(P["paddle_rim"]),
                      self.paddle, line=0.005)]
        self.paddle_texts = {}
        self.paddle_text("2/10")
        for ob in self.paddle_parts:
            core.hide(ob)

    def paddle_text(self, value):
        if value not in self.paddle_texts:
            core.owner("hero")
            size = 0.13 if len(value) <= 4 else 0.52 / len(value)
            ob = core.text("paddle_text", value, size, core.flat(C.INK), self.paddle, (0, -0.02, 0),
                           (math.radians(90), 0, 0))
            core.hide(ob)
            self.paddle_texts[value] = ob
        return self.paddle_texts[value]

    # -------------------------------------------------------------- acting
    def face_rest(self):
        return core.xf(self.pos, self.yaw, (0, 0, HEAD_Z))

    def face_points(self, depsgraph):
        m = self.head.evaluated_get(depsgraph).matrix_world
        return [m @ Vector((x, -0.212, 0.18 + z))
                for x, z in ((-face.EX, face.EZ), (face.EX, face.EZ), (0, face.MZ))]

    def _turn(self, t, ease=0.22, yaw=None, pitch=None, roll=None, sink=None):
        for index, value in ((0, pitch), (1, roll), (2, yaw)):
            if value is not None:
                self.tl.key(self.head, "rotation_euler", value, t, ease, index)
        if sink is not None:
            self.tl.key(self.head, "location", 0.06 - sink, t, ease, 2)

    def look(self, point, t):
        d = Vector(point) - self.face_rest()
        local = (math.atan2(d.x, -d.y) - math.radians(self.yaw) + math.pi) % (2 * math.pi) - math.pi
        yaw = _clamp(local, -0.95, 0.95)
        self._turn(t, yaw=yaw, pitch=_clamp(math.atan2(-d.z, math.hypot(d.x, d.y)), -0.2, 0.22))
        self.face.gaze(self.tl, _clamp((local - yaw) * 1.6, -1, 1), 0, t)

    def _ik(self, side, target, pole):
        sh = Vector(self.arms[side][0].location)
        d = Vector(target) - sh
        reach = _clamp(d.length, 0.06, UPPER + FORE - 0.002)
        u = d.normalized()
        bend = math.acos(_clamp((UPPER ** 2 + reach ** 2 - FORE ** 2) / (2 * UPPER * reach), -1, 1))
        p = (Vector(pole) - u * Vector(pole).dot(u)).normalized()
        elbow = sh + (u * math.cos(bend) + p * math.sin(bend)) * UPPER
        q1 = (elbow - sh).to_track_quat("-Z", "Y")
        q2 = (q1.inverted() @ (sh + u * reach - elbow)).to_track_quat("-Z", "Y")
        return q1.to_euler(), q2.to_euler()

    def _arm_to(self, side, t, ease=0.18, target=None, pole=None):
        sh, el = self.arms[side]
        first, second = self._ik(side, target, pole) if target else ((0, -side * 0.2, 0), (0, 0, 0))
        for i in range(3):
            self.tl.key(sh, "rotation_euler", first[i], t, ease, i)
            self.tl.key(el, "rotation_euler", second[i], t, ease, i)

    def headlamp(self, on, t):
        self.tl.key(core.strength_of(self.lens_mat), "default_value", 5.0 if on else 0.45, t, 0.0)
        self.tl.show(self.lamp_halo, on, t)
        self.tl.key(self.lamp_point.data, "energy", 0.5 if on else 0.0, t, 0.04)
        self.tl.key(self.lamp_spot.data, "energy", 45.0 if on else 0.0, t, 0.04)

    def do(self, action, t, ctx, value=None):
        tl = self.tl
        if action in face.EXPRESSIONS:
            self.face.expression(tl, action, t)
            mouth = face.EXPRESSIONS[action][-1]
            self.face.mouth(tl, mouth, t)
            self.mouth_log.append((t, mouth))
        elif action == "blink":
            self.face.blink(tl, t)
        elif action in ("look_camera", "look_monster"):
            self.look(ctx["cam"] if action == "look_camera" else ctx["monster"], t)
        elif action.startswith("eyes_"):
            x, y = {"left": (-1, 0), "right": (1, 0), "up": (0, 1), "down": (0, -1), "center": (0, 0)}[action[5:]]
            self.face.gaze(tl, x, y, t)
        elif action == "head_reset":
            self._turn(t, yaw=0, pitch=0, roll=0, sink=0)
            self.face.gaze(tl, 0, 0, t)
        elif action == "chin_tuck":
            self._turn(t, 0.3, pitch=0.1, sink=0.045)
        elif action == "chin_up":
            self._turn(t, pitch=-0.14, sink=0)
        elif action == "look_down":
            self._turn(t, pitch=0.3)
        elif action in ("tilt_left", "tilt_right"):
            self._turn(t, 0.25, roll=-0.17 if action == "tilt_left" else 0.17)
        elif action == "nod":
            self._turn(t, 0.14, pitch=0.24)
            self._turn(t + 0.18, 0.14, pitch=0)
        elif action == "shake_head":
            for i, yaw in enumerate((-0.3, 0.3, -0.2, 0)):
                self._turn(t + i * 0.16, 0.14, yaw=yaw)
        elif action == "brow_raise":
            tl.key(self.face.brows[1]["lift"], "value", 1.0, t, 0.12)
        elif action == "paddle":
            chosen = self.paddle_text(str(value or "2/10"))
            for ob in self.paddle_parts:
                tl.show(ob, True, t)
            for ob in self.paddle_texts.values():
                tl.show(ob, ob == chosen, t)
            for i in range(3):
                tl.key(self.paddle, "scale", 0.55, t, 0, i)
                tl.key(self.paddle, "scale", 1.12, t, 0.12, i)
                tl.key(self.paddle, "scale", 1.0, t + 0.14, 0.1, i)
            self._arm_to(-1, t, 0.12, (-0.36, -0.17, 0.40), (-1, 0, -1))
        elif action == "paddle_down":
            for ob in self.paddle_parts + list(self.paddle_texts.values()):
                tl.show(ob, False, t)
            self._arm_to(-1, t)
        elif action in ARM_POSES:
            for side, (target, pole) in ARM_POSES[action].items():
                self._arm_to(side, t, 0.18, target, pole)
        elif action == "arms_rest":
            for side in (-1, 1):
                self._arm_to(side, t)
        elif action in ("headlamp_on", "headlamp_off"):
            self.headlamp(action == "headlamp_on", t)
        elif action == "step_back":
            tl.key(self.root, "location", self.pos.x - 0.14, t, 0.3, 0)
        elif action == "lean_in":
            tl.key(self.hips, "rotation_euler", 0.14, t, 0.25, 0)
        elif action == "stand_up":
            tl.key(self.hips, "rotation_euler", 0.0, t, 0.25, 0)
        else:
            raise ValueError(f"unknown hero action '{action}' (see guides/acting.md)")

    def talk(self, samples, end):
        from .audio import viseme
        for t, level, vowel in samples:
            self.face.mouth(self.tl, viseme(level, vowel), t)
        base = "rest"
        for when, mouth in self.mouth_log:
            if when <= end:
                base = mouth
        self.face.mouth(self.tl, base, end)

    def idle(self, total, rng):
        t, up = 0.0, True
        while t < total:
            self.tl.key(self.hips, "location", 0.427 if up else 0.42, t, 0.85, 2)
            t, up = t + 0.9, not up
        t = rng.uniform(1.2, 2.6)
        while t < total - 0.2:
            self.face.blink(self.tl, t)
            t += rng.uniform(2.3, 4.2)
