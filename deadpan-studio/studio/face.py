"""Flat features wrapped onto a curved head, so they turn with it in real 3D."""
import math

from mathutils import Vector

from . import config as C
from . import core
from .config import WREN as P

EX, EZ = 0.082, -0.012        # eye centre
RX, RZ = 0.052, 0.058         # eye radius
MZ = -0.094                   # mouth height

# name: (half lid, wide, lower squint, left brow (lift, angry, worried), right brow, mouth)
EXPRESSIONS = {
    "neutral": (0.15, 0, 0, (0, 0, 0), (0, 0, 0), "rest"),
    "deadpan": (1.0, 0, 0, (-0.25, 0, 0), (-0.25, 0, 0), "rest"),
    "judging": (0.55, 0, 1.0, (-0.3, 0.2, 0), (0.9, 0, 0), "rest"),
    "surprised": (0, 1.0, 0, (1, 0, 0), (1, 0, 0), "o"),
    "worried": (0, 0.5, 0, (0.2, 0, 1), (0.2, 0, 1), "frown"),
    "smug": (0.7, 0, 0.6, (-0.2, 0, 0), (0.7, 0, 0), "smile"),
    "happy": (0, 0, 0.7, (0.4, 0, 0), (0.4, 0, 0), "smile"),
    "angry": (0.45, 0, 0.3, (-0.3, 1, 0), (-0.3, 1, 0), "frown"),
}


class Surface:
    """The front of a superellipsoid head: places 2D (x, z) drawings onto it."""

    def __init__(self, a, b, c, n, center):
        self.a, self.b, self.c, self.n = a, b, c, n
        self.center = Vector(center)

    def at(self, x, z, off):
        a, b, c, n = self.a, self.b, self.c, self.n
        y = -b * max(1 - abs(x / a) ** n - abs(z / c) ** n, 0.0004) ** (1 / n)
        g = Vector((math.copysign(abs(x / a) ** (n - 1) / a, x), -(abs(y / b) ** (n - 1)) / b,
                    math.copysign(abs(z / c) ** (n - 1) / c, z)))
        return tuple(Vector((x, y, z)) + g.normalized() * off + self.center)

    def patch(self, outline, off, rings=5):
        m = len(outline)
        cx = sum(p[0] for p in outline) / m
        cz = sum(p[1] for p in outline) / m
        area = sum(outline[i][0] * outline[(i + 1) % m][1] - outline[(i + 1) % m][0] * outline[i][1]
                   for i in range(m))
        if area < 0:
            outline = outline[::-1]
        verts = []
        for k in range(rings):
            s = 1 - k / rings
            verts += [self.at(cx + (x - cx) * s, cz + (z - cz) * s, off) for x, z in outline]
        verts.append(self.at(cx, cz, off))
        faces = [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i)
                 for k in range(rings - 1) for i in range(m)]
        base = (rings - 1) * m
        faces += [(base + i, base + (i + 1) % m, len(verts) - 1) for i in range(m)]
        return verts, faces

    def grid(self, rows, off):
        """rows run top to bottom, each left to right."""
        cols = len(rows[0])
        verts = [self.at(x, z, off) for row in rows for x, z in row]
        faces = [((r + 1) * cols + i, (r + 1) * cols + i + 1, r * cols + i + 1, r * cols + i)
                 for r in range(len(rows) - 1) for i in range(cols - 1)]
        return verts, faces


def ellipse(cx, cz, rx, rz, count=28):
    return [(cx + rx * math.cos(2 * math.pi * i / count), cz + rz * math.sin(2 * math.pi * i / count))
            for i in range(count)]


def add_shape(ob, name, verts, low=0.0):
    if ob.data.shape_keys is None:
        ob.shape_key_add(name="Basis", from_mix=False)
    key = ob.shape_key_add(name=name, from_mix=False)
    for i, v in enumerate(verts):
        key.data[i].co = v
    key.value = 0.0
    key.slider_min = low
    return key


def lid_rows(cx, amount, upper=True, cols=17, rows=5, cz=EZ, rx=RX, rz=RZ, slant=0.0, side=1):
    """A lid as a grid that follows the eye outline; 'amount' is how much of the eye it covers."""
    rx, rz = rx + 0.008, rz + 0.008
    out = [[] for _ in range(rows)]
    for i in range(cols):
        u = -1 + 2 * i / (cols - 1)
        h = math.sqrt(max(0.0, 1 - u * u))
        top, bot = cz + rz * h, cz - rz * h
        edge = cz + rz - amount * 2 * rz if upper else cz - rz + amount * 2 * rz
        if upper:
            edge -= slant * rz * u * -side          # slant > 0 lowers the inner end (angry)
        edge = min(max(edge, bot), top)
        a, b = (top, edge) if upper else (edge, bot)
        for r in range(rows):
            out[r].append((cx + rx * u, a + (b - a) * r / (rows - 1)))
    return out


def lash_rows(cx, amount, upper=True, thick=0.0055, **kw):
    lid = lid_rows(cx, amount, upper, rows=2, **kw)
    edge = lid[1] if upper else lid[0]
    return [[(x, z + thick) for x, z in edge], [(x, z - thick) for x, z in edge]]


_lid, _lash = lid_rows, lash_rows


class Face:
    def __init__(self, surf, parent):
        self.s, self.parent = surf, parent
        self.half, self.wide, self.squint, self.brows = [], [], [], []
        self.gaze_x, self.gaze_y, self.blinkers, self.mouths = [], [], [], {}
        ink = core.flat(C.INK)
        lid = core.toon(P["skin_shade"])
        for side in (-1, 1):
            self._eye(side, ink, lid)
        self._details()
        self._mouths(ink)

    def part(self, name, geo, mat):
        return core.mesh(name, geo, mat, self.parent)

    def _eye(self, side, ink, lid):
        s, cx = self.s, side * EX
        self.part("eye_ring", s.patch(ellipse(cx, EZ, RX + 0.007, RZ + 0.007), 0.0015), ink)
        self.part("eye_white", s.patch(ellipse(cx, EZ, RX, RZ), 0.003), core.toon(P["eye"]))
        for name, dx, dz, r, off, color in (
                ("iris", 0, 0, 0.032, 0.0045, P["iris"]), ("pupil", 0, 0, 0.019, 0.006, P["pupil"]),
                ("glint", -0.012, 0.015, 0.0095, 0.0075, "#FFFFFF"),
                ("glint2", 0.011, -0.012, 0.0045, 0.0075, "#FFFFFF")):
            def dot(ox=0.0, oz=0.0):
                return s.patch(ellipse(cx + dx + ox, EZ + dz + oz, r, r, 16), off, 3)
            ob = self.part(name, dot(), core.flat(color))
            self.gaze_x.append(add_shape(ob, "gaze_x", dot(ox=0.017)[0], -1.0))
            self.gaze_y.append(add_shape(ob, "gaze_y", dot(oz=0.014)[0], -1.0))
        # upper lid and lash share the same two expression keys
        for name, maker, off, mat in (("lid_up", _lid, 0.009, lid), ("lash", _lash, 0.0105, ink)):
            ob = self.part(name, s.grid(maker(cx, 0.13), off), mat)
            self.half.append(add_shape(ob, "half", s.grid(maker(cx, 0.52), off)[0]))
            self.wide.append(add_shape(ob, "wide", s.grid(maker(cx, -0.02), off)[0]))
        ob = self.part("lid_low", s.grid(_lid(cx, 0.0, False), 0.009), lid)
        self.squint.append(add_shape(ob, "squint", s.grid(_lid(cx, 0.34, False), 0.009)[0]))
        ob = self.part("lid_low_line", s.grid(_lash(cx, 0.0, False, 0.0025), 0.0105), ink)
        self.squint.append(add_shape(ob, "squint", s.grid(_lash(cx, 0.34, False, 0.0025), 0.0105)[0]))
        for ob in (self.part("blink_lid", s.grid(_lid(cx, 1.05), 0.012), lid),
                   self.part("blink_lash", s.grid(_lash(cx, 0.88), 0.0135), ink)):
            core.hide(ob)
            self.blinkers.append(ob)
        self.brows.append(self._brow(side))

    def _brow(self, side):
        def rows(lift=0, angry=0, worried=0):
            top, bot, w = [], [], 0.086
            for i in range(11):
                u = i / 10
                inner = u if side < 0 else 1 - u
                x = side * EX - w / 2 + w * u
                z = (EZ + RZ + 0.028 + 0.008 * math.sin(math.pi * u) + lift * 0.03
                     + angry * (0.008 - 0.034 * inner) + worried * (-0.006 + 0.03 * inner))
                th = 0.0068 * (0.55 + 0.45 * math.sin(math.pi * u))
                top.append((x, z + th))
                bot.append((x, z - th))
            return [top, bot]
        ob = self.part("brow", self.s.grid(rows(), 0.013), core.flat("#3A1C12"))
        return {k: add_shape(ob, k, self.s.grid(rows(**{k: 1}), 0.013)[0], -1.0 if k == "lift" else 0.0)
                for k in ("lift", "angry", "worried")}

    def _details(self):
        s = self.s
        core.mesh("nose", core.superellipsoid(0.017, 0.016, 0.016), core.toon(P["skin_shade"], rim=0.8),
                  self.parent, s.at(0, -0.048, 0.003), line=0.0025)
        for side in (-1, 1):
            self.part("blush", s.patch(ellipse(side * 0.13, MZ + 0.033, 0.026, 0.013), 0.0012),
                      core.toon(P["blush"]))
            for dx, dz in ((0.112, 0.047), (0.132, 0.055), (0.15, 0.044)):
                self.part("freckle", s.patch(ellipse(side * dx, MZ + dz, 0.0042, 0.0042, 10), 0.0022, 2),
                          core.flat(P["freckle"]))

    def _mouths(self, ink):
        s = self.s
        inside, tongue, tooth = core.flat(P["mouth"]), core.flat(P["tongue"]), core.flat(P["tooth"])

        def curve(half, base, bend, th=0.0045):
            xs = [-half + 2 * half * i / 14 for i in range(15)]
            mid = [(x, MZ + base + bend * (x / half) ** 2) for x in xs]
            return s.grid([[(x, z + th) for x, z in mid], [(x, z - th) for x, z in mid]], 0.004)

        def hole(rx, rz, extra=()):
            obs = [self.part("m_ring", s.patch(ellipse(0, MZ, rx + 0.004, rz + 0.004), 0.003), ink),
                   self.part("m_in", s.patch(ellipse(0, MZ, rx, rz), 0.0042), inside)]
            return obs + list(extra)

        def dee(w, top, depth):
            low = [(w * math.cos(math.pi + math.pi * i / 20), MZ + top + depth * math.sin(math.pi + math.pi * i / 20))
                   for i in range(21)]
            return low + [(w - 2 * w * i / 8, MZ + top) for i in range(1, 8)]

        self.mouths["rest"] = [self.part("m_rest", curve(0.031, 0.0, 0.0), ink)]
        self.mouths["smile"] = [self.part("m_smile", curve(0.039, -0.006, 0.016), ink)]
        self.mouths["frown"] = [self.part("m_frown", curve(0.034, 0.005, -0.013), ink)]
        self.mouths["small"] = hole(0.018, 0.012)
        self.mouths["open"] = hole(0.028, 0.022, [self.part(
            "m_tongue", s.patch(ellipse(0, MZ - 0.011, 0.017, 0.008), 0.0054), tongue)])
        self.mouths["o"] = hole(0.017, 0.022)
        self.mouths["wide"] = [
            self.part("m_ring", s.patch(dee(0.05, 0.017, 0.049), 0.003), ink),
            self.part("m_in", s.patch(dee(0.045, 0.013, 0.042), 0.0042), inside),
            self.part("m_teeth", s.grid([[(x / 1000, MZ + 0.012) for x in range(-36, 37, 9)],
                                         [(x / 1000, MZ + 0.001) for x in range(-36, 37, 9)]], 0.0058), tooth),
            self.part("m_tongue", s.patch(ellipse(0, MZ - 0.018, 0.024, 0.008), 0.0056), tongue)]
        for name, obs in self.mouths.items():
            for ob in obs:
                core.hide(ob, name != "rest")

    # -------------------------------------------------------------- acting
    def mouth(self, tl, name, t):
        for key, obs in self.mouths.items():
            for ob in obs:
                tl.show(ob, key == name, t)

    def expression(self, tl, name, t, ease=0.16):
        half, wide, squint, left, right, _ = EXPRESSIONS[name]
        for keys, value in ((self.half, half), (self.wide, wide), (self.squint, squint)):
            for k in keys:
                tl.key(k, "value", value, t, ease)
        for brow, values in zip(self.brows, (left, right)):
            for k, value in zip(("lift", "angry", "worried"), values):
                tl.key(brow[k], "value", value, t, ease)

    def gaze(self, tl, x, y, t, ease=0.08):
        for k in self.gaze_x:
            tl.key(k, "value", x, t, ease)
        for k in self.gaze_y:
            tl.key(k, "value", y, t, ease)

    def blink(self, tl, t):
        for ob in self.blinkers:
            tl.show(ob, True, t)
            tl.show(ob, False, t + 0.1)
