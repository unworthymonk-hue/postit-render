"""Mixamo mocap: import clips once, retarget per character, blend on NLA tracks.

Every shot segment gets its own NLA track. Consecutive segments overlap by
BLEND_FRAMES, and the later strip blends in over the earlier one.
"""
from pathlib import Path

import bpy

import compat_bpy
import config
import framing
from characters import HEAD, HIPS, import_model, rest_length

HIPS_LOCATION = f'pose.bones["{HIPS}"].location'


def _remove_datablock(obj):
    data = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    if data is not None and data.users == 0:
        for collection in (bpy.data.armatures, bpy.data.meshes):
            if data.name in collection:
                collection.remove(data)
                break


def import_clip(path: Path, key: str) -> dict:
    """Import one Mixamo FBX, keep its action, discard the rig it came with."""
    objs = import_model(path, use_anim=True)
    arms = [o for o in objs if o.type == "ARMATURE"]
    try:
        if not arms:
            raise RuntimeError(f"{path.name} has no armature. Download it from Mixamo as FBX.")
        arm = arms[0]
        if HIPS not in arm.data.bones:
            raise RuntimeError(f"{path.name} is not a Mixamo animation (no {HIPS} bone).")
        ad = arm.animation_data
        if ad is None or ad.action is None:
            raise RuntimeError(f"{path.name} contains no keyframes. Re-export from Mixamo.")
        action = ad.action
        action.name = f"src_{key}"
        compat_bpy.ensure_fake_user(action)
        # The FBX export also keys the armature object's own location, rotation and scale.
        # Bound to a character, those channels would overwrite its normalised transform on
        # every frame, so only bone channels are kept.
        pruned = compat_bpy.prune_fcurves(action, lambda fc: fc.data_path.startswith("pose.bones"))
        if pruned:
            print(f"[mocap] {path.name}: dropped {pruned} object-level channel(s); the pipeline owns root transforms")
        start, end = action.frame_range
        rest = rest_length(arm, HIPS, HEAD)
        length = max(1.0, end - start)
    finally:
        for o in objs:
            if o.name in bpy.data.objects:
                _remove_datablock(o)
    return {"key": key, "action": action, "rest_len": rest, "length": length, "path": path}


class ActionCache:
    """Per-character copies of each clip, with Hips bob retargeted to that character."""

    def __init__(self):
        self.copies = {}

    def get(self, clip: dict, role: str, char_rest_len: float):
        cache_key = (role, clip["key"])
        if cache_key in self.copies:
            return self.copies[cache_key]
        act = clip["action"].copy()
        act.name = f"{role}__{clip['key']}"
        compat_bpy.ensure_fake_user(act)
        factor = framing.retarget_location_factor(char_rest_len, clip["rest_len"])
        if abs(factor - 1.0) > 1e-4:
            for fc in compat_bpy.fcurves_of(act):
                if fc.data_path != HIPS_LOCATION:
                    continue
                for kp in fc.keyframe_points:
                    kp.co[1] = kp.co[1] * factor
                    kp.handle_left[1] = kp.handle_left[1] * factor
                    kp.handle_right[1] = kp.handle_right[1] * factor
                fc.update()
        self.copies[cache_key] = act
        return act


def bind_segment(arm, action, start: int, end: int, name: str, blend_in: float = 0.0,
                 hold: bool = False) -> None:
    """Put one action on its own NLA track, spanning exactly [start, end]."""
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = None
    track = ad.nla_tracks.new()
    track.name = name
    clip_len = max(1.0, action.frame_range[1] - action.frame_range[0])
    strip = track.strips.new(name, int(start), action)
    strip.repeat = (end - start) / clip_len  # fractional repeat trims the last cycle exactly
    strip.extrapolation = "HOLD" if hold else "NOTHING"
    strip.blend_in = min(blend_in, strip.frame_end - strip.frame_start)
    strip.use_auto_blend = False
    compat_bpy.bind_slot(strip, action)
    if abs(strip.frame_end - end) > 0.5:
        compat_bpy.set_strip_end(strip, end)


def segment_start(segment_frames, is_first: bool) -> int:
    """First frame a segment is active. Later segments start early so they can blend in."""
    s = segment_frames[0]
    return s if is_first else s - config.BLEND_FRAMES


def key_influence(constraint, start: int, end: int) -> None:
    """Keyframe a constraint on for [start, end] and off either side, with hard steps."""
    for frame, value in ((start - 1, 0.0), (start, 1.0), (end, 1.0), (end + 1, 0.0)):
        constraint.influence = value
        constraint.keyframe_insert(data_path="influence", frame=max(0, frame))
    ad = constraint.id_data.animation_data
    if ad and ad.action:
        for fc in compat_bpy.fcurves_of(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
