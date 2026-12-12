"""Real character meshes: import a Mixamo .glb/.fbx, check the rig, normalise height.

No character geometry is ever built from bpy primitives. A missing or non-Mixamo
character stops the build with a clear message instead of rendering a stand-in.
"""
from pathlib import Path

import bpy
from mathutils import Vector

HIPS = "mixamorig:Hips"
HEAD = "mixamorig:Head"
REQUIRED_BONES = (HIPS, HEAD, "mixamorig:LeftFoot", "mixamorig:LeftToeBase",
                  "mixamorig:LeftArm", "mixamorig:RightArm", "mixamorig:RightForeArm",
                  "mixamorig:RightHand", "mixamorig:Spine")


def _names() -> set:
    return {o.name for o in bpy.data.objects}


def import_model(path: Path, use_anim: bool) -> list:
    before = _names()
    if path.suffix.lower() == ".glb":
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        bpy.ops.import_scene.fbx(filepath=str(path), use_anim=use_anim)
    return [o for o in bpy.data.objects if o.name not in before]


def character_meshes(objs, arm) -> list:
    """Meshes that belong to the character: parented to the rig or deformed by it."""
    out = []
    for o in objs:
        if o.type != "MESH":
            continue
        skinned = any(m.type == "ARMATURE" and m.object is arm for m in o.modifiers)
        if o.parent is arm or skinned:
            out.append(o)
    return out


def root_of(obj):
    while obj.parent is not None:
        obj = obj.parent
    return obj


def world_height(meshes: list) -> float:
    zs = []
    for m in meshes:
        for corner in m.bound_box:
            zs.append((m.matrix_world @ Vector(corner)).z)
    return max(zs) - min(zs) if zs else 0.0


def rest_length(arm, a: str, b: str) -> float:
    """Rest-pose distance between two bones, in armature data units."""
    bones = arm.data.bones
    return (bones[a].head_local - bones[b].head_local).length


def load_character(path: Path, role: str, height_m: float, origin: Vector) -> dict:
    objs = import_model(path, use_anim=False)
    arms = [o for o in objs if o.type == "ARMATURE"]
    if not arms:
        raise RuntimeError(f"{path.name} has no armature. Use a Mixamo export (auto-rigged, With Skin), "
                           "or a GLB whose mesh is skinned to its armature.")
    arm = arms[0]
    missing = [b for b in REQUIRED_BONES if b not in arm.data.bones]
    if missing:
        raise RuntimeError(f"{path.name} is not a Mixamo rig (missing {missing[:3]}). "
                           "Re-download the character from mixamo.com as T-Pose FBX (With Skin).")
    root = root_of(arm)
    meshes = character_meshes(objs, arm)
    if not meshes:
        raise RuntimeError(f"{path.name} has no mesh skinned to its armature.")

    # Anything the import added that is not the character (stray scene objects) would
    # skew the height and could end up in frame. Remove it.
    keep = {arm, root} | set(meshes) | {o for o in objs if o.type == "EMPTY" and root_of(o) is root}
    strays = [o for o in objs if o not in keep]
    stray_names = [o.name for o in strays]
    for o in strays:
        bpy.data.objects.remove(o, do_unlink=True)
    objs = [o for o in objs if o in keep]
    if stray_names:
        print(f"[characters] removed {len(stray_names)} stray object(s) from {path.name}: "
              f"{', '.join(stray_names)}")

    arm.animation_data_clear()  # GLB files can carry clips we never want
    bpy.context.view_layer.update()
    h = world_height(meshes)
    if h <= 0:
        raise RuntimeError(f"{path.name}: character mesh has zero height.")
    root.scale = root.scale * (height_m / h)  # foreign unit scales are normalised here
    root.location = origin
    bpy.context.view_layer.update()

    arm.name = f"{role}_rig"
    return {
        "role": role,
        "arm": arm,
        "root": root,
        "meshes": meshes,
        "objs": objs,
        "rest_len": rest_length(arm, HIPS, HEAD),
    }


def _rig_vec(arm, a: str, b: str):
    """World-space XY direction from bone a to bone b, rest pose."""
    d = arm.matrix_world.to_3x3() @ (arm.data.bones[b].head_local - arm.data.bones[a].head_local)
    d.z = 0.0
    return d.normalized() if d.length > 1e-9 else Vector((0.0, 1.0, 0.0))


def heading(arm) -> Vector:
    """Unit forward vector: from the left foot toward the left toe, in world XY."""
    return _rig_vec(arm, "mixamorig:LeftFoot", "mixamorig:LeftToeBase")


def right_side(arm) -> Vector:
    """Unit vector toward the character's right side, from the skeleton (left arm to right arm)."""
    return _rig_vec(arm, "mixamorig:LeftArm", "mixamorig:RightArm")


def bone_world_head(arm, name: str) -> Vector:
    pb = arm.pose.bones[name]
    return (arm.matrix_world @ pb.matrix).translation.copy()


def bone_world_matrix(arm, name: str):
    return arm.matrix_world @ arm.pose.bones[name].matrix


def evaluate(scene, frame: int) -> None:
    """Move to a frame and refresh every pose matrix before reading any bone."""
    scene.frame_set(frame)
    bpy.context.view_layer.update()
