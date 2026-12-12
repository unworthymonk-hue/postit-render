"""Props and hand-held objects. Props are simple solids, never characters.

The phone is parented to the right hand, and a two-bone IK chain (hand, forearm,
upper arm) raises the hand to eye line. The chair is sized from the measured
hip height in the sitting pose, so it cannot clip the body.
"""
import math

import bpy
from mathutils import Matrix, Vector

import config
import framing
from characters import HEAD, bone_world_head, evaluate, heading, right_side

RIGHT_HAND = "mixamorig:RightHand"
RIGHT_FOREARM = "mixamorig:RightForeArm"
RIGHT_ARM = "mixamorig:RightArm"
HIPS = "mixamorig:Hips"


def _link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def flat_material(name: str, rgb, emission: float = 0.0, roughness: float = 0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def make_box(name: str, size, location, material=None, rotation_z: float = 0.0):
    hx, hy, hz = (s / 2.0 for s in size)
    verts = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
             (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    _link(obj)
    obj.location = location
    obj.rotation_euler = (0.0, 0.0, rotation_z)
    if material is not None:
        obj.data.materials.append(material)
    return obj


def make_empty(name: str, location):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = 0.08
    _link(obj)
    obj.location = location
    return obj


def make_phone(rig, material):
    phone = make_box("phone", config.PHONE_DIMS_M, (0, 0, 0), material)
    phone.parent = rig
    phone.parent_type = "BONE"
    phone.parent_bone = RIGHT_HAND
    return phone


def solve_phone(scene, rig, phone, solve_frame: int, eye_offset=config.PHONE_EYE_OFFSET) -> dict:
    """Aim the IK chain at the eye-line point, then pin the phone in the hand there."""
    # Targets start at the origin; the IK constraint is attached before the first solve.
    hand_target = make_empty("ik_phone_target", (0, 0, 0))
    elbow_pole = make_empty("ik_elbow_pole", (0, 0, 0))
    pb = rig.pose.bones[RIGHT_HAND]
    con = pb.constraints.new("IK")
    con.target = hand_target
    con.pole_target = elbow_pole
    con.chain_count = 3
    con.pole_angle = 0.0
    con.use_tail = True
    con.use_stretch = False
    con.iterations = 500
    con.influence = 1.0  # must be live while solving; keyframes take over afterwards

    evaluate(scene, solve_frame)
    fwd = heading(rig)
    right = right_side(rig)
    head = bone_world_head(rig, HEAD)
    elbow = bone_world_head(rig, RIGHT_FOREARM)
    centre = Vector(framing.phone_eye_point(tuple(head), tuple(right), tuple(fwd), eye_offset))
    hand_target.location = centre
    elbow_pole.location = elbow + right * 0.2 - fwd * 0.2

    evaluate(scene, solve_frame)
    hand_bone = rig.pose.bones[RIGHT_HAND]
    hand_tip = rig.matrix_world @ (hand_bone.matrix @ Vector((0.0, hand_bone.bone.length, 0.0)))
    miss = (hand_tip - centre).length

    rot = fwd.to_track_quat("Z", "Y")
    phone.matrix_world = Matrix.LocRotScale(centre, rot, Vector(config.PHONE_DIMS_M))
    bpy.context.view_layer.update()
    return {"constraint": con, "target": hand_target, "pole": elbow_pole, "hand_miss_m": miss,
            "phone_centre": centre, "head_z": head.z}


def build_chair(floor_z: float, hips_xy: Vector, seat_top_z: float, fwd: Vector, material):
    """Chair whose seat sits just under the hips and whose back is behind the spine.

    Local +Y points along the character's forward direction, so the backrest sits
    at negative local Y, behind the body.
    """
    theta = math.atan2(-fwd.x, fwd.y)
    c, s = math.cos(theta), math.sin(theta)

    def place(x: float, y: float) -> tuple:
        return (hips_xy.x + x * c - y * s, hips_xy.y + x * s + y * c)

    seat_centre_z = seat_top_z - 0.025
    leg_h = seat_top_z - 0.05 - floor_z
    leg_centre_z = floor_z + leg_h / 2.0
    sx, sy = place(0.0, -0.03)
    bx, by = place(0.0, -0.27)
    objs = [
        make_box("chair_seat", (0.46, 0.46, 0.05), (sx, sy, seat_centre_z), material, theta),
        make_box("chair_back", (0.46, 0.05, 0.50), (bx, by, seat_top_z + 0.25), material, theta),
    ]
    for i, (lx, ly) in enumerate(((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19))):
        px, py = place(lx, ly)
        objs.append(make_box(f"chair_leg_{i}", (0.04, 0.04, leg_h), (px, py, leg_centre_z), material, theta))
    return objs


def seat_height_from_pose(scene, rig, frame: int) -> tuple:
    """Hips world position in the seated pose, and the seat-top height beneath them."""
    evaluate(scene, frame)
    hips = bone_world_head(rig, HIPS)
    return hips, hips.z - 0.12
