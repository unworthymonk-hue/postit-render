"""Shot cameras: placement, moves, and framing that is measured on screen, not guessed.

Cameras use VERTICAL sensor fit, so sensor height sets the 9:16 framing. Each
camera aims with a Track To constraint at a bone-parented target, so it follows
the actor's head through animation.
"""
import random

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

import config
import framing
from props import make_empty


def new_camera(name: str, lens_mm: float, location: Vector):
    data = bpy.data.cameras.new(name)
    data.lens = lens_mm
    data.sensor_fit = "VERTICAL"
    data.sensor_height = config.CAMERA_SENSOR_HEIGHT_MM
    data.dof.use_dof = False  # depth of field off, so burned-in captions stay sharp
    cam = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = location
    return cam


def aim_at(cam, target) -> None:
    con = cam.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"


def look_target(rig, bone: str, name: str):
    """Empty bone-parented to a head bone, so the aim point follows the actor."""
    empty = make_empty(name, (0, 0, 0))
    empty.parent = rig
    empty.parent_type = "BONE"
    empty.parent_bone = bone
    empty.location = (0, 0, 0)
    return empty


def camera_location(origin: Vector, right: Vector, fwd: Vector, offset) -> Vector:
    """Offset given as (right, forward, up) metres from the origin, in the character's frame."""
    ox, oy, oz = offset
    return origin + right * ox + fwd * oy + Vector((0, 0, oz))


def apply_move(cam, move: str, frames: tuple, rng: random.Random, fwd: Vector, right: Vector) -> None:
    f0, f1 = frames
    if move == "static":
        return
    if move == "handheld":
        for f in range(f0, f1 + 1, 3):
            cam.delta_location = Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.02, 0.02),
                                         rng.uniform(-0.03, 0.03)))
            cam.keyframe_insert("delta_location", frame=f)
        return
    if move == "dolly_in":
        cam.delta_location = Vector((0, 0, 0))
        cam.keyframe_insert("delta_location", frame=f0)
        cam.delta_location = -fwd * 0.9
        cam.keyframe_insert("delta_location", frame=f1)
        return
    if move == "whip":
        base = cam.data.lens
        cam.data.lens = base
        cam.data.keyframe_insert("lens", frame=max(0, f0 - 1))
        cam.data.lens = base * 1.9
        cam.data.keyframe_insert("lens", frame=f0 + 2)
        cam.data.lens = base
        cam.data.keyframe_insert("lens", frame=f0 + 8)
        cam.delta_location = right * 0.8
        cam.keyframe_insert("delta_location", frame=f0 + 2)
        cam.delta_location = Vector((0, 0, 0))
        cam.keyframe_insert("delta_location", frame=f0 + 8)
        return
    raise ValueError(f"unknown camera move '{move}'")


def screen_rect(scene, cam, obj):
    """Object's bounding box on screen, as (x0, y0, x1, y1) fractions, v from bottom. None if behind."""
    xs, ys = [], []
    for corner in obj.bound_box:
        uvw = world_to_camera_view(scene, cam, obj.matrix_world @ Vector(corner))
        if uvw.z <= 0:
            return None
        xs.append(uvw.x)
        ys.append(uvw.y)
    return (min(xs), min(ys), max(xs), max(ys))


def union_rect(rects):
    rects = [r for r in rects if r is not None]
    if not rects:
        return None
    return (min(r[0] for r in rects), min(r[1] for r in rects),
            max(r[2] for r in rects), max(r[3] for r in rects))


def frame_to_fill(scene, cam, meshes, centre: Vector, fwd: Vector, height_m: float,
                  fill: float, lens_mm: float, max_iter: int = 8):
    """Dolly the camera until the meshes fill `fill` of frame height, measured on screen.

    Starts from the analytic distance, then corrects using the measured fill. Fill is
    inversely proportional to distance, so each correction is exact in principle.
    Returns (achieved_fill, history) so a non-converging frame shows up in diagnostics.
    """
    d = framing.distance_for_fill(height_m, lens_mm, config.CAMERA_SENSOR_HEIGHT_MM, fill)
    achieved, history = 0.0, []
    for _ in range(max_iter):
        cam.location = centre + fwd * d
        bpy.context.view_layer.update()
        rect = union_rect([screen_rect(scene, cam, m) for m in meshes])
        if rect is None:  # something sits behind the lens: back off and retry
            d *= 1.5
            history.append(None)
            continue
        achieved = rect[3] - rect[1]
        history.append(round(achieved, 4))
        if abs(achieved - fill) < 0.015:
            break
        d *= achieved / fill
    return achieved, history
