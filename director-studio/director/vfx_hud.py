"""VFX: glow, stadium HUD pills, and captions placed in a clear band.

HUD pills and captions are parented to the shot camera, so they hold a fixed spot
in frame. Each caption band is checked against the measured screen rectangles of
wall signs and characters, and a caption never lands on one of them.
"""
import math

import bpy
from mathutils import Vector

import compat_bpy
import config
import framing
import props
from cameras import screen_rect


def setup_compositor(scene, width: int, height: int, grade: bool = True) -> None:
    """Glow, then an optional split-tone grade and edge vignette.

    RenderLayers -> FOG_GLOW (threshold above the captions) -> Lift/Gamma/Gain balance
    -> multiply vignette -> Composite. The vignette is an ellipse mask, blurred, and
    multiplied in at GRADE["vignette"] strength.
    """
    tree = compat_bpy.compositor_tree(scene)
    tree.nodes.clear()
    links = tree.links
    rl = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    compat_bpy.set_glare(glare, config.GLOW_THRESHOLD, config.GLOW_SIZE)
    glare.mix = config.GLOW_MIX
    links.new(rl.outputs["Image"], glare.inputs["Image"])
    last = glare.outputs["Image"]

    if grade:
        balance = tree.nodes.new("CompositorNodeColorBalance")
        balance.correction_method = "LIFT_GAMMA_GAIN"
        balance.lift = config.GRADE["lift"]
        balance.gamma = config.GRADE["gamma"]
        balance.gain = config.GRADE["gain"]
        links.new(last, balance.inputs["Image"])
        last = balance.outputs["Image"]

        if config.GRADE["vignette"] > 0.0:
            mask = tree.nodes.new("CompositorNodeEllipseMask")
            mask.mask_width = 0.88
            mask.mask_height = 0.92
            blur = tree.nodes.new("CompositorNodeBlur")
            blur.filter_type = "FAST_GAUSS"
            blur.use_relative = False
            blur.size_x = max(1, int(width * 0.12))
            blur.size_y = max(1, int(height * 0.12))
            multiply = tree.nodes.new("CompositorNodeMixRGB")
            multiply.blend_type = "MULTIPLY"
            multiply.inputs["Fac"].default_value = config.GRADE["vignette"]
            links.new(mask.outputs["Mask"], blur.inputs["Image"])
            links.new(last, multiply.inputs[1])
            links.new(blur.outputs["Image"], multiply.inputs[2])
            last = multiply.outputs["Image"]

    comp = tree.nodes.new("CompositorNodeComposite")
    links.new(last, comp.inputs["Image"])


def view_extents(cam, depth: float, aspect: float):
    """Half width and half height of the visible frame at a given depth in front of the camera."""
    half_h = depth * (config.CAMERA_SENSOR_HEIGHT_MM / 2.0) / cam.data.lens
    return half_h * aspect, half_h


def _frame_to_camera(cam, depth: float, aspect: float, u: float, v: float) -> Vector:
    """Camera-local point at `depth` in front of the lens for frame fractions (u, v)."""
    half_w, half_h = view_extents(cam, depth, aspect)
    return Vector(((2 * u - 1) * half_w, (2 * v - 1) * half_h, -depth))


def _stadium_points(width: float, height: float, steps: int = 12):
    r = height / 2.0
    offset = width / 2.0 - r
    pts = []
    for i in range(steps + 1):
        a = -math.pi / 2 + math.pi * i / steps
        pts.append((offset + r * math.cos(a), r * math.sin(a)))
    for i in range(steps + 1):
        a = math.pi / 2 + math.pi * i / steps
        pts.append((-offset + r * math.cos(a), r * math.sin(a)))
    return pts


def _parented_to_cam(cam, obj, local: Vector):
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = cam
    obj.location = local
    obj.visible_shadow = False  # overlays must never cast shadows onto the set
    return obj


def _add_pill(cam, name: str, local: Vector, width: float, height: float, rgb, emission: float):
    mesh = bpy.data.meshes.new(name)
    pts = _stadium_points(width, height)
    mesh.from_pydata([(x, y, 0.0) for x, y in pts], [], [tuple(range(len(pts)))])
    mesh.update()
    pill = bpy.data.objects.new(name, mesh)
    pill.data.materials.append(props.flat_material(f"{name}_mat", rgb, emission=emission))
    _parented_to_cam(cam, pill, local)
    return pill


def add_hud_pill(cam, text: str, aspect: float, depth: float = 2.0):
    """Top-centre HUD stadium pill with a text label, on the camera."""
    v_lo, v_hi = config.HUD_BAND_V
    centre = _frame_to_camera(cam, depth, aspect, 0.5, (v_lo + v_hi) / 2)
    half_w, half_h = view_extents(cam, depth, aspect)
    width = config.HUD_WIDTH_FRAC * 2 * half_w
    height = (v_hi - v_lo) * 2 * half_h
    pill = _add_pill(cam, "hud_pill", centre, width, height, (0.02, 0.02, 0.03), 0.05)
    _add_label(cam, text, centre + Vector((0, 0, 0.001)), width * 0.9, height * 0.55,
               config.HUD_EMISSION, "hud_label")
    return pill


def _add_label(cam, text: str, local: Vector, max_width: float, max_height: float,
               emission: float, name: str):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = text
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    fit_by_width = max_width / max(1.0, len(text) * 0.6)
    curve.size = min(max_height, fit_by_width)
    obj = bpy.data.objects.new(name, curve)
    obj.data.materials.append(props.flat_material(f"{name}_mat", (1.0, 1.0, 1.0), emission=emission))
    _parented_to_cam(cam, obj, local)
    return obj


def hud_rect():
    """Frame-fraction box of the top-centre HUD pill: captions never overlap it."""
    v_lo, v_hi = config.HUD_BAND_V
    half = config.HUD_WIDTH_FRAC / 2.0
    return (0.5 - half, v_lo, 0.5 + half, v_hi)


def add_caption(cam, scene, text: str, aspect: float, blockers, sample_frames, depth: float = 2.0):
    """Place a caption in the first clear band. blockers(frame) returns wall-sign rects to avoid.

    Returns (center_v, clear). clear=False means every band collided, so the first band
    is used and the caller should warn.
    """
    rects = [hud_rect()]  # the HUD pill is fixed in frame, so its box is known up front
    for f in sample_frames:
        scene.frame_set(f)
        bpy.context.view_layer.update()
        rects.extend(blockers(f))
    centre_v, clear = framing.choose_caption_band(text, rects)
    cap_box = framing.caption_rect(config.CAPTION_CENTER_X, centre_v, text)
    half_w, half_h = view_extents(cam, depth, aspect)
    local = _frame_to_camera(cam, depth, aspect, config.CAPTION_CENTER_X, centre_v)
    font_h = config.CAPTION_FONT_V * 2 * half_h
    text_w = (cap_box[2] - cap_box[0]) * 2 * half_w
    # Captions sit on a dark plate, so white text stays legible over a white character.
    _add_pill(cam, "caption_plate", local, text_w + font_h * 0.8, font_h * 1.7,
              (0.02, 0.02, 0.03), 0.0)
    _add_label(cam, text, local + Vector((0, 0, 0.001)), text_w, font_h,
               config.CAPTION_EMISSION, "caption")
    return centre_v, clear


def blocker_rects(scene, cam, objs, frame):
    """Screen rectangles of the given objects at a frame, for caption placement."""
    out = []
    for obj in objs:
        r = screen_rect(scene, cam, obj)
        if r is not None:
            out.append(r)
    return out
