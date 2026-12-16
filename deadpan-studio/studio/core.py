"""Blender shims, materials, mesh primitives and a keyframe timeline."""
import math

import bpy
from mathutils import Matrix, Vector

from . import config as C

_cache = {}
_owner = "set"


def reset():
    global _owner
    _cache.clear()
    _owner = "set"


# ------------------------------------------------------------------ version shims
def set_engine(scene):
    for name in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):     # 5.x, then 4.2-4.5
        try:
            scene.render.engine = name
            return name
        except TypeError:
            continue
    raise RuntimeError("EEVEE was not found. Please use Blender 4.2 or newer.")


def set_media(scene, kind):
    settings = scene.render.image_settings
    if hasattr(settings, "media_type"):
        settings.media_type = kind                           # Blender 5.x
    settings.file_format = "FFMPEG" if kind == "VIDEO" else "PNG"


def add_sound(scene, path):
    editor = scene.sequence_editor or scene.sequence_editor_create()
    strips = editor.strips if hasattr(editor, "strips") else editor.sequences
    return strips.new_sound("voice", str(path), 1, 1)


# ------------------------------------------------------------------ materials
def _lin(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def rgba(hex_color, a=1.0):
    h = hex_color.lstrip("#")
    return tuple(_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (a,)


def _material(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree


def _feed(nt, socket, value):
    if isinstance(value, bpy.types.NodeSocket):
        nt.links.new(value, socket)
    else:
        socket.default_value = value


def _math(nt, kind, op, a, b=None, scale=None):
    node = nt.nodes.new(kind)
    node.operation = op
    _feed(nt, node.inputs[0], a)
    if b is not None:
        _feed(nt, node.inputs[1], b)
    if scale is not None:
        _feed(nt, node.inputs["Scale"], scale)
    return node.outputs["Value"] if op == "LENGTH" else node.outputs[0]


def _ramp(nt, fac, stops):
    node = nt.nodes.new("ShaderNodeValToRGB")
    _feed(nt, node.inputs["Fac"], fac)
    els = node.color_ramp.elements
    while len(els) > 1:
        els.remove(els[-1])
    els[0].position = stops[0][0]
    els[0].color = (stops[0][1],) * 3 + (1,)
    for pos, val in stops[1:]:
        els.new(pos).color = (val,) * 3 + (1,)
    return node.outputs["Color"]


def _finish(nt, shader):
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(shader, out.inputs["Surface"])


def _emission(nt, color, strength=1.0):
    node = nt.nodes.new("ShaderNodeEmission")
    _feed(nt, node.inputs["Color"], color)
    node.inputs["Strength"].default_value = strength
    return node.outputs[0]


def _blended(m):
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    else:
        m.blend_method = "BLEND"


def _see_through(nt, color, alpha, strength=1.0):
    clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    _feed(nt, mix.inputs["Fac"], alpha)
    nt.links.new(clear.outputs[0], mix.inputs[1])
    nt.links.new(_emission(nt, color, strength), mix.inputs[2])
    return mix.outputs[0]


def toon(hex_color, rim=0.0, spill=0.22, dim=1.0):
    """Cel shading from real lamps, plus a rim that only shows where light lands."""
    key = ("toon", hex_color, rim, spill, dim)
    if key in _cache:
        return _cache[key]
    m, nt = _material("toon_" + hex_color)
    diffuse = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.inputs["Color"].default_value = (1, 1, 1, 1)
    lit = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(diffuse.outputs[0], lit.inputs[0])
    lum = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(lit.outputs["Color"], lum.inputs[0])
    vm = "ShaderNodeVectorMath"
    shade = _math(nt, vm, "MULTIPLY", _ramp(nt, lum.outputs[0], C.TOON_STOPS), C.NIGHT_TINT)
    tint = _math(nt, vm, "SCALE", lit.outputs["Color"], scale=spill)
    color = _math(nt, vm, "MULTIPLY", _math(nt, vm, "ADD", shade, tint), tuple(c * dim for c in rgba(hex_color)[:3]))
    if rim:
        weight = nt.nodes.new("ShaderNodeLayerWeight")
        weight.inputs["Blend"].default_value = 0.35
        edge = _ramp(nt, weight.outputs["Facing"], [(0.52, 0.0), (0.62, 1.0)])
        glow = _math(nt, vm, "SCALE", _math(nt, vm, "MULTIPLY", edge, lit.outputs["Color"]), scale=rim)
        color = _math(nt, vm, "ADD", color, glow)
    _finish(nt, _emission(nt, color))
    _cache[key] = m
    return m


def flat(hex_color, strength=1.0, unique=False):
    key = ("flat", hex_color, strength)
    if not unique and key in _cache:
        return _cache[key]
    m, nt = _material("flat_" + hex_color)
    _finish(nt, _emission(nt, rgba(hex_color), strength))
    if not unique:
        _cache[key] = m
    return m


def strength_of(material):
    """The emission strength socket, so it can be keyframed."""
    return next(n for n in material.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]


def glassy(hex_color, alpha):
    key = ("glassy", hex_color, alpha)
    if key not in _cache:
        m, nt = _material("glassy_" + hex_color)
        _finish(nt, _see_through(nt, rgba(hex_color), alpha))
        _blended(m)
        _cache[key] = m
    return _cache[key]


def halo(hex_color, alpha=0.5, power=2.2, strength=1.0):
    """Soft radial glow for a card whose local X/Z run from -1 to 1."""
    key = ("halo", hex_color, alpha, power, strength)
    if key not in _cache:
        m, nt = _material("halo_" + hex_color)
        coords = nt.nodes.new("ShaderNodeTexCoord")
        dist = _math(nt, "ShaderNodeVectorMath", "LENGTH", coords.outputs["Object"])
        inv = _math(nt, "ShaderNodeMath", "SUBTRACT", 1.0, dist)
        inv = _math(nt, "ShaderNodeMath", "MAXIMUM", inv, 0.0)
        fall = _math(nt, "ShaderNodeMath", "POWER", inv, power)
        _finish(nt, _see_through(nt, rgba(hex_color),
                                 _math(nt, "ShaderNodeMath", "MULTIPLY", fall, alpha), strength))
        _blended(m)
        _cache[key] = m
    return _cache[key]


def image_material(path):
    m, nt = _material("plate")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    _finish(nt, _emission(nt, tex.outputs["Color"]))
    return m


def ink():
    if "ink" not in _cache:
        m, nt = _material("ink")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        clear = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
        nt.links.new(_emission(nt, rgba(C.INK)), mix.inputs[1])
        nt.links.new(clear.outputs[0], mix.inputs[2])
        _finish(nt, mix.outputs[0])
        m.use_backface_culling = True
        if hasattr(m, "use_backface_culling_shadow"):
            m.use_backface_culling_shadow = True
        _cache["ink"] = m
    return _cache["ink"]


def outline(ob, width=C.OUTLINE):
    """Inverted-hull outline: a flipped shell whose near side is culled away."""
    ob.data.materials.append(ink())
    mod = ob.modifiers.new("outline", "SOLIDIFY")
    mod.thickness = width
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = len(ob.data.materials) - 1
    return ob


# ------------------------------------------------------------------ objects
def owner(name):
    global _owner
    _owner = name


def link(ob, parent=None, tag=None):
    name = tag or _owner
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(coll)
    coll.objects.link(ob)
    ob["owner"] = name
    if parent is not None:
        ob.parent = parent
    return ob


def mesh(name, geo, mat, parent=None, loc=(0, 0, 0), smooth=True, line=None, tag=None):
    verts, faces = geo
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    if smooth:
        data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    data.materials.append(mat)
    ob = bpy.data.objects.new(name, data)
    ob.location = loc
    link(ob, parent, tag)
    if line:
        outline(ob, line)
    return ob


def empty(name, parent=None, loc=(0, 0, 0), size=0.07):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = size
    ob.location = loc
    return link(ob, parent)


def text(name, body, size, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), font=None, tag=None):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    if font:
        curve.font = font
    curve.materials.append(mat)
    ob = bpy.data.objects.new(name, curve)
    ob.location = loc
    ob.rotation_euler = rot
    return link(ob, parent, tag)


def light(kind, name, color, energy, parent=None, loc=(0, 0, 0), aim=None):
    data = bpy.data.lights.new(name, kind)
    data.color = rgba(color)[:3]
    data.energy = energy
    ob = bpy.data.objects.new(name, data)
    ob.location = loc
    if aim:
        ob.rotation_euler = Vector(aim).to_track_quat("-Z", "Y").to_euler()
    return link(ob, parent)


def xf(pos, yaw_deg, local):
    """A point given in a character's own space, in world space."""
    return Vector(pos) + Matrix.Rotation(math.radians(yaw_deg), 3, "Z") @ Vector(local)


# ------------------------------------------------------------------ geometry
def _rings(n_rings, seg, first, last):
    faces = [(0, 1 + (j + 1) % seg, 1 + j) for j in range(seg)]
    for i in range(n_rings - 1):
        for j in range(seg):
            a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    base = 1 + (n_rings - 1) * seg
    faces += [(base + j, base + (j + 1) % seg, last) for j in range(seg)]
    return faces


def superellipsoid(a, b, c, n=2.0, seg=36, rings=24):
    """n=2 is an ellipsoid; larger n turns it into a soft-cornered box."""
    verts = [(0, 0, -c)]
    for i in range(1, rings):
        phi = -math.pi / 2 + math.pi * i / rings
        for j in range(seg):
            th = 2 * math.pi * j / seg
            d = (math.cos(phi) * math.cos(th), math.cos(phi) * math.sin(th), math.sin(phi))
            r = (abs(d[0] / a) ** n + abs(d[1] / b) ** n + abs(d[2] / c) ** n) ** (-1 / n)
            verts.append((d[0] * r, d[1] * r, d[2] * r))
    verts.append((0, 0, c))
    return verts, _rings(rings - 1, seg, 0, len(verts) - 1)


def capsule(r, length, seg=18, cap=7):
    """Hangs downward: sphere centres at z=0 and z=-length."""
    levels = []
    for i in range(1, cap + 1):
        phi = -math.pi / 2 + (math.pi / 2) * i / cap
        levels.append((r * math.cos(phi), -length + r * math.sin(phi)))
    for i in range(cap):
        phi = (math.pi / 2) * i / cap
        levels.append((r * math.cos(phi), r * math.sin(phi)))
    verts = [(0, 0, -length - r)]
    for rad, z in levels:
        verts += [(rad * math.cos(2 * math.pi * j / seg), rad * math.sin(2 * math.pi * j / seg), z)
                  for j in range(seg)]
    verts.append((0, 0, r))
    return verts, _rings(len(levels), seg, 0, len(verts) - 1)


def tube(points, radius, seg=10, closed=False):
    pts = [Vector(p) for p in points]
    n = len(pts)
    radii = list(radius) if isinstance(radius, (list, tuple)) else [radius] * n
    tangents = []
    for i in range(n):
        ahead = pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)]
        behind = pts[(i - 1) % n] if closed else pts[max(i - 1, 0)]
        tangents.append((ahead - behind).normalized())
    up = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((1, 0, 0))
    normal = (up - tangents[0] * up.dot(tangents[0])).normalized()
    verts = []
    for p, t, r in zip(pts, tangents, radii):
        normal = (normal - t * normal.dot(t)).normalized()
        side = t.cross(normal)
        for j in range(seg):
            th = 2 * math.pi * j / seg
            verts.append(tuple(p + (normal * math.cos(th) + side * math.sin(th)) * r))
    faces = []
    for i in range(n if closed else n - 1):
        k = (i + 1) % n
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            faces.append((a, b, k * seg + (j + 1) % seg, k * seg + j))
    if not closed:
        faces.append(tuple(reversed(range(seg))))
        faces.append(tuple(range((n - 1) * seg, n * seg)))
    return verts, faces


def disc(r, depth, seg=32):
    """A short cylinder facing -Y."""
    ring = [(r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg)) for j in range(seg)]
    verts = [(x, -depth / 2, z) for x, z in ring] + [(x, depth / 2, z) for x, z in ring]
    faces = [tuple(range(seg)), tuple(reversed(range(seg, 2 * seg)))]
    faces += [(j, j + seg, (j + 1) % seg + seg, (j + 1) % seg) for j in range(seg)]
    return verts, faces


def box(sx, sy, sz):
    x, y, z = sx / 2, sy / 2, sz / 2
    verts = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
             (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return verts, faces


def card(name, mat, loc, scale=(1, 1, 1), rot=(0, 0, 0), parent=None, tag="fx"):
    """A flat square facing -Y, used for glows."""
    ob = mesh(name, ([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)]), mat,
              parent, loc, smooth=False, tag=tag)
    ob.scale = scale
    ob.rotation_euler = rot
    return ob


def hide(ob, hidden=True):
    ob.hide_render = hidden
    ob.hide_viewport = hidden


# ------------------------------------------------------------------ animation
class Timeline:
    """Collects events in any order, then writes keyframes in time order with clean holds."""

    def __init__(self, fps):
        self.fps = fps
        self.channels = {}
        self.count = 0

    def frame(self, t):
        return max(1, int(round(t * self.fps)) + 1)

    def key(self, target, path, value, t, ease=0.2, index=-1):
        ident = (target.as_pointer(), path, index)
        channel = self.channels.setdefault(ident, (target, path, index, []))
        self.count += 1
        channel[3].append((self.frame(t), int(round(ease * self.fps)), self.count, value))

    def show(self, ob, visible, t):
        self.key(ob, "hide_render", not visible, t, 0)
        self.key(ob, "hide_viewport", not visible, t, 0)

    def bake(self):
        for target, path, index, events in self.channels.values():
            events.sort(key=lambda e: (e[0], e[2]))
            current = getattr(target, path)
            if index >= 0:
                current = current[index]

            def put(value, frame):
                if index >= 0:
                    getattr(target, path)[index] = value
                else:
                    setattr(target, path, value)
                target.keyframe_insert(path, index=index, frame=frame)

            put(current, 1)
            last = 1
            for frame, ease, _, value in events:
                start = max(frame, last)
                if ease <= 0:
                    if start - 1 > last:
                        put(current, start - 1)
                    put(value, start)
                    last = start
                else:
                    put(current, start)
                    put(value, start + ease)
                    last = start + ease
                current = value
