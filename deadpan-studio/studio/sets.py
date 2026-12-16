"""Locations, lights, rain and ripples."""
import math
from pathlib import Path

import bpy

from . import config as C
from . import core

def T(hex_color, **kw):
    return core.toon(hex_color, dim=C.SET_DIM, **kw)



def build(meta, project_dir, frames, rng):
    core.owner("set")
    name = meta.get("set", "street")
    if name == "street":
        _street(frames, rng)
    elif name == "bedroom":
        _bedroom(frames, rng)
    elif name == "plate":
        _plate(meta, Path(project_dir))
    else:
        raise ValueError(f"unknown set '{name}' (street, bedroom or plate)")
    _lights()


def _world(color):
    world = bpy.data.worlds.new("night")
    if world.node_tree is None:
        world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = core.rgba(color)
    bg.inputs["Strength"].default_value = 1.0
    bpy.context.scene.world = world


def _lights():
    core.light("SUN", "key", "#C9D6FF", 2.1, aim=(0.42, 0.62, -0.66))
    fill = core.light("SUN", "fill", "#8F7BD0", 0.55, aim=(-0.7, 0.45, -0.35))
    fill.data.use_shadow = False


def _on_floor(ob):
    ob.rotation_euler.x = math.radians(-90)
    return ob


# ------------------------------------------------------------------ street
def _street(frames, rng):
    _world("#141A2E")
    core.mesh("road", core.box(16, 6, 0.1), T("#2C3140"), loc=(0, -3.58, -0.08), smooth=False)
    core.mesh("sidewalk", core.box(16, 3.4, 0.06), T("#3A404F"), loc=(0, 1.12, -0.03), smooth=False)
    core.mesh("curb", core.box(16, 0.09, 0.07), T("#8D97AD"), loc=(0, -0.6, -0.01), smooth=False)
    for i in range(-12, 13):
        core.mesh("hedge", core.superellipsoid(0.24, 0.19, 0.27, 3), T("#1F4A3A", rim=0.8),
                  loc=(i * 0.42 + rng.uniform(-0.05, 0.05), 1.5, 0.25), line=0.005)
    core.mesh("wall", core.box(16, 0.2, 4.5), T("#272C3C"), loc=(0, 2.75, 2.25), smooth=False)
    for z in (1.72, 2.95):
        core.mesh("ledge", core.box(16, 0.14, 0.07), T("#353B4E"), loc=(0, 2.62, z), smooth=False)
    for z in (1.18, 2.36, 3.55):
        for col in range(9):
            x = -4.2 + col * 1.05
            core.mesh("frame", core.box(0.6, 0.05, 0.74), T("#171A26"), loc=(x, 2.64, z), smooth=False)
            lit = rng.random() < 0.42
            pane = core.flat(rng.choice(("#F4B45E", "#E79A4A", "#F7C878")), 0.85) if lit else T("#1B2440")
            core.mesh("pane", core.box(0.5, 0.02, 0.64), pane, loc=(x, 2.61, z), smooth=False)
            if lit:
                for dx in (-0.2, -0.14, 0.15, 0.21):
                    core.mesh("curtain", core.box(0.03, 0.006, 0.64), core.flat("#B9773A", 0.8),
                              loc=(x + dx, 2.595, z), smooth=False)
            core.mesh("mullion", core.box(0.025, 0.01, 0.64), T("#171A26"), loc=(x, 2.59, z), smooth=False)
    lamp = (-0.7, 1.2)
    core.mesh("pole", core.tube([(-1.02, 1.35, 0), (-1.02, 1.35, 2.3), (-0.9, 1.3, 2.45), (lamp[0] + 0.04, lamp[1] + 0.02, 2.45)],
                                0.035), T("#1B1D29"), line=0.006)
    core.mesh("lamp_head", core.box(0.26, 0.22, 0.09), T("#1B1D29"), loc=(lamp[0], lamp[1], 2.45), smooth=False)
    core.mesh("bulb", core.box(0.17, 0.15, 0.03), core.flat("#FFE2B0", 2.0), loc=(lamp[0], lamp[1], 2.4), smooth=False)
    core.card("lamp_glow", core.halo("#FFC477", 0.6), (lamp[0], lamp[1] - 0.1, 2.36), (0.75, 1, 0.75))
    core.light("POINT", "street", "#FFB867", 70, loc=(lamp[0], lamp[1] - 0.2, 2.25))
    for x, y, color, a, r in ((-0.7, 0.2, "#FFB867", 0.16, 1.5), (0.5, -0.8, "#9FD8FF", 0.13, 1.0)):
        core.card("light_pool", core.halo(color, a, 1.3), (x, y, 0.012), (r, 1, r * 0.5),   # light spilled on wet ground
                  (math.radians(-90), 0, 0))
    rain(frames, rng)
    ripples(frames, rng)


# ------------------------------------------------------------------ bedroom
def _bedroom(frames, rng):
    _world("#121737")
    for i in range(22):
        core.mesh("plank", core.box(0.3, 4.4, 0.06), T(("#5A3A30", "#533429", "#603F33")[i % 3]),
                  loc=(-3.15 + i * 0.3, 0.2, -0.03), smooth=False)
    _on_floor(core.mesh("rug", core.disc(0.95, 0.012), T("#7C3B52"), loc=(0.05, 0.0, 0.007)))
    core.mesh("back_wall", core.box(10, 0.1, 5), T("#2E376B"), loc=(0, 1.75, 2.5), smooth=False)
    core.mesh("side_wall", core.box(0.1, 5, 5), T("#252D59"), loc=(-2.35, -0.7, 2.5), smooth=False)
    for i in range(-12, 13):
        core.mesh("stripe", core.box(0.07, 0.006, 5), T("#333D75"), loc=(i * 0.3, 1.697, 2.5), smooth=False)
    core.mesh("skirting", core.box(10, 0.03, 0.12), T("#C9C3E0"), loc=(0, 1.69, 0.06), smooth=False)
    wx, wz = 0.2, 1.55
    core.mesh("window_frame", core.box(1.02, 0.05, 1.12), T("#C9D0F0"), loc=(wx, 1.68, wz), smooth=False)
    core.mesh("night_sky", core.box(0.9, 0.02, 1.0), core.flat("#1C2C62"), loc=(wx, 1.65, wz), smooth=False)
    core.mesh("moon", core.disc(0.12, 0.01), core.flat("#EEF3FF", 1.3), loc=(wx + 0.18, 1.635, wz + 0.22))
    core.card("moon_glow", core.halo("#BFD4FF", 0.6), (wx + 0.18, 1.62, wz + 0.22), (0.4, 1, 0.4))
    core.mesh("mullion_v", core.box(0.04, 0.02, 1.0), T("#C9D0F0"), loc=(wx, 1.63, wz), smooth=False)
    core.mesh("mullion_h", core.box(0.9, 0.02, 0.04), T("#C9D0F0"), loc=(wx, 1.63, wz), smooth=False)
    core.mesh("sill", core.box(1.1, 0.14, 0.05), T("#C9D0F0"), loc=(wx, 1.62, wz - 0.58), smooth=False)
    core.mesh("rod", core.tube([(-0.6, 1.6, 2.22), (1.0, 1.6, 2.22)], 0.015), T("#C9C3E0"))
    for x in (-0.42, -0.34, 0.74, 0.82):
        core.mesh("curtain", core.tube([(x, 1.6, 2.2), (x + 0.01, 1.6, 1.5), (x, 1.6, 0.95)], [0.06, 0.07, 0.065]),
                  T("#3D4A8F", rim=0.8), line=0.005)
    core.mesh("poster", core.box(0.42, 0.02, 0.56), T("#14183A"), loc=(-0.95, 1.68, 1.75), smooth=False)
    core.mesh("poster_moon", core.disc(0.08, 0.01), core.flat("#F2E7B8"), loc=(-0.95, 1.665, 1.8))
    core.mesh("bed_frame", core.box(1.5, 0.75, 0.24), T("#5A3A30"), loc=(-1.55, 1.28, 0.12), smooth=False)
    core.mesh("blanket", core.superellipsoid(0.74, 0.36, 0.14, 4), T("#3F61B3", rim=0.8), loc=(-1.55, 1.28, 0.34),
              line=0.006)
    core.mesh("pillow", core.superellipsoid(0.22, 0.28, 0.09, 3), T("#E7E4F5"), loc=(-2.0, 1.3, 0.48), line=0.005)
    core.mesh("headboard", core.box(0.08, 0.75, 0.7), T("#5A3A30"), loc=(-2.3, 1.28, 0.45), smooth=False)
    core.mesh("nightstand", core.box(0.42, 0.36, 0.46), T("#5A3A30"), loc=(1.4, 1.45, 0.23), smooth=False)
    core.mesh("lamp_stem", core.capsule(0.025, 0.1), T("#C9C3E0"), loc=(1.4, 1.45, 0.58))
    core.mesh("lamp_globe", core.superellipsoid(0.15, 0.15, 0.15), core.flat("#FFF1D0", 1.3), loc=(1.4, 1.45, 0.72))
    core.card("lamp_halo", core.halo("#FFD79A", 0.65), (1.4, 1.3, 0.72), (0.55, 1, 0.55))
    core.light("POINT", "bedside", "#FFC27A", 35, loc=(1.4, 1.2, 0.78))
    core.light("POINT", "moonlight", "#8FB4FF", 25, loc=(wx, 1.3, 1.7))


# ------------------------------------------------------------------ plate
def _plate(meta, project_dir):
    """Your own painted or generated backdrop on a flat card, with a floor in front of it."""
    name = meta.get("plate")
    path = project_dir / name if name else None
    if not path or not path.exists():
        raise FileNotFoundError("set 'plate' needs an image. Add  # plate: yourfile.png  to the script.")
    _world("#151A2C")
    material = core.image_material(path)
    img = next(n for n in material.node_tree.nodes if n.type == "TEX_IMAGE").image
    h = 7.5
    w = h * img.size[0] / max(1, img.size[1])
    ob = core.mesh("plate", ([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)],
                             [(0, 1, 2, 3)]), material, loc=(0, 2.4, 1.9), smooth=False)
    uv = ob.data.uv_layers.new(name="UVMap")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        if hasattr(uv, "uv"):
            uv.uv[i].vector = c
        else:
            uv.data[i].uv = c
    core.mesh("floor", core.box(8, 4.4, 0.06), T("#2A2B36"), loc=(0, 0.2, -0.03), smooth=False)


# ------------------------------------------------------------------ weather
def rain(frames, rng):
    fall = 3.6
    mat = core.glassy("#CBD8F0", 0.38)
    for k, period in enumerate((15, 18, 21)):
        verts, faces = [], []
        for _ in range(140):
            x, y, z = rng.uniform(-3.2, 3.2), rng.uniform(-0.75, 2.5), rng.uniform(0, fall)
            length = rng.uniform(0.09, 0.2)
            for dz in (0, fall):
                i = len(verts)
                verts += [(x - 0.0024, y, z + dz), (x + 0.0024, y, z + dz),
                          (x + 0.0024 + length * 0.07, y, z + dz + length),
                          (x - 0.0024 + length * 0.07, y, z + dz + length)]
                faces.append((i, i + 1, i + 2, i + 3))
        ob = core.mesh(f"rain{k}", (verts, faces), mat, smooth=False, tag="fx")
        for frame in range(1, frames + 1):        # one key per frame, so the fall is perfectly steady
            ob.location.z = -fall * ((frame + 5 * k) % period) / period
            ob.keyframe_insert("location", index=2, frame=frame)


def ripples(frames, rng):
    ring = core.tube([(math.cos(a), math.sin(a), 0) for a in (2 * math.pi * i / 28 for i in range(28))],
                     0.07, 6, closed=True)
    mat = core.glassy("#D5E2FA", 0.4)
    for _ in range(14):
        ob = core.mesh("ripple", ring, mat, loc=(rng.uniform(-1.5, 1.6), rng.uniform(-1.9, -0.75), -0.026),
                       tag="fx")
        period = rng.randint(22, 34)
        f = 1 - rng.randint(0, period)
        while f <= frames:                          # grow while visible; the shrink back happens hidden
            for frame, size in ((f, 0.012), (f + period - 8, 0.085)):
                ob.scale = (size, size, size * 0.3)
                ob.keyframe_insert("scale", frame=frame)
            for frame, hidden in ((f, False), (f + period - 8, True)):
                core.hide(ob, hidden)
                ob.keyframe_insert("hide_render", frame=frame)
                ob.keyframe_insert("hide_viewport", frame=frame)
            f += period
