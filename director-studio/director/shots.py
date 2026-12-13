"""Shot orchestration: build one shot's actors, mocap, props, stage, camera, lights, overlays."""
import random
import bpy
from mathutils import Vector

import asset_finder
import compat_bpy
import cameras
import characters
import config
import mixamo_4fixes_patch as patch
import mocap_nla
import props
import sets
import vfx_hud


class Context:
    """Shared state across shots: imported clips, retarget cache, world segments, warnings."""

    def __init__(self, scene, plan: dict, assets: dict, mode: str):
        self.scene = scene
        self.plan = plan
        self.assets = assets
        self.mode = mode
        preset = config.PRESETS[mode]
        self.aspect = preset["width"] / preset["height"]
        self.clips: dict = {}
        self.cache = mocap_nla.ActionCache()
        self.world_shots: list = []
        self.warnings: list = []
        self.report: dict = {}

    def clip(self, key: str) -> dict:
        if key not in self.clips:
            self.clips[key] = mocap_nla.import_clip(self.assets["clips"][key], key)
        return self.clips[key]

    def warn(self, shot_id: str, message: str) -> None:
        self.warnings.append(f"{shot_id}: {message}")
        print(f"[WARN] {shot_id}: {message}")


def build_shot(index: int, shot: dict, ctx: Context) -> None:
    scene = ctx.scene
    sid = shot["id"]
    f0, f1 = shot["frames"]
    mid = (f0 + f1) // 2
    origin = Vector((index * config.SHOT_SPACING_M, 0.0, 0.0))
    rng = random.Random(index * 7919 + 17)
    info: dict = {"frames": [f0, f1]}

    hero = None
    if shot.get("hero"):
        hero = characters.load_character(ctx.assets["characters"]["hero"], f"hero_{index}",
                                         config.HERO_HEIGHT_M, origin)
    monster = None
    if shot.get("monster"):
        monster = characters.load_character(ctx.assets["characters"]["monster"], f"monster_{index}",
                                            config.MONSTER_HEIGHT_M, origin)

    for actor in (hero, monster):
        if actor is not None:
            patch.fix_mixamo_hair_and_roughness(actor["arm"])

    ref = hero or monster
    fwd = characters.heading(ref["arm"])
    right = characters.right_side(ref["arm"])
    if monster and hero:
        ox, oy, oz = shot.get("monster_offset", [0.0, -1.6, 0.0])
        monster["root"].location = origin + right * ox + fwd * oy + Vector((0, 0, oz))

    for role, actor in (("hero", hero), ("monster", monster)):
        if actor is None:
            continue
        segments = shot[role]
        for k, seg in enumerate(segments):
            clip = ctx.clip(seg["clip"])
            action = ctx.cache.get(clip, role, actor["rest_len"])
            s, e = seg["frames"]
            start = mocap_nla.segment_start((s, e), is_first=(k == 0))
            mocap_nla.bind_segment(actor["arm"], action, start, e,
                                   name=f"{sid}_{role}_{k}",
                                   blend_in=float(config.BLEND_FRAMES) if k > 0 else 0.0)

    parallax = shot.get("parallax")
    stage_walls = shot.get("walls", shot.get("sky") == "interior")
    floor_map = None
    if parallax:
        # 4-fix patch Fix 1: real 3D corridor along the sprint line (heading -Y),
        # starting behind the runner so pillars/neon rush past the tracking camera.
        corridor_origin = (origin.x, 6.0 if parallax == "vault" else 8.0, 0.0)
        if parallax == "vault":
            patch.build_vault_parallax_corridor(
                origin=corridor_origin, length=45.0,
                collection_name=f"Set_Vault_Parallax_{index}", direction=(0.0, -1.0, 0.0))
        else:
            patch.build_street_parallax_corridor(
                origin=corridor_origin, length=55.0,
                collection_name=f"Set_Street_Parallax_{index}", direction=(0.0, -1.0, 0.0))
        if parallax == "vault":
            # Dark end cap: without it the bright interior HDRI shows as a white
            # rectangle through the corridor mouth behind the runner.
            cap_mat = props.flat_material(f"parallax_vault_endcap_{index}", (0.03, 0.03, 0.035), roughness=0.9)
            sets.make_plane(f"vault_endcap_{index}", 5.6, 3.4,
                            Vector((origin.x, corridor_origin[1] + 0.2, 1.7)), (0, -1, 0), cap_mat)
        info["parallax"] = parallax
    else:
        tex_pick = asset_finder.pick_texture_set(ctx.assets["textures"], shot.get("floor", "concrete"))
        floor, floor_map, _ = sets.build_floor_and_walls(origin, fwd, tex_pick[1], stage_walls)
        info["texture_set"] = tex_pick[0]

    if shot.get("scroll") and floor_map is not None:
        speed = float(shot["scroll"]["speed"])
        # Ground slides backwards under a runner, so the texture offset runs against heading.
        travel = -fwd * (speed * (f1 - f0) / config.FPS / 2.0)  # texture units: metres / 2 m tile
        floor_map.inputs["Location"].default_value = (0.0, 0.0, 0.0)
        floor_map.inputs["Location"].keyframe_insert("default_value", frame=f0)
        floor_map.inputs["Location"].default_value = (travel.x, travel.y, 0.0)
        floor_map.inputs["Location"].keyframe_insert("default_value", frame=f1)
        _linear(floor.data.materials[0].node_tree)

    signs = []
    if stage_walls and not parallax and shot.get("sign", True):
        signs.append(sets.add_wall_sign(origin, fwd, right))

    if hero is not None:
        if any(seg["clip"] == "texting" for seg in shot["hero"]):
            seg = next(seg for seg in shot["hero"] if seg["clip"] == "texting")
            s, e = seg["frames"]
            phone = props.make_phone(hero["arm"], props.flat_material("phone_mat", (0.2, 0.85, 1.0), emission=0.8))
            solved = props.solve_phone(scene, hero["arm"], phone, (s + e) // 2)
            mocap_nla.key_influence(solved["constraint"], s, e)
            info["phone_hand_miss_m"] = round(solved["hand_miss_m"], 4)
            info["phone_centre_z_m"] = round(solved["phone_centre"].z, 3)
            info["head_z_m"] = round(solved["head_z"], 3)
            if solved["hand_miss_m"] > 0.12:
                ctx.warn(sid, f"hand misses the eye-line target by {solved['hand_miss_m']:.2f} m; "
                              "check the arm IK in preview")

        if "chair" in shot.get("props", []):
            s, e = shot["hero"][0]["frames"]
            hips, seat_top = props.seat_height_from_pose(scene, hero["arm"], (s + e) // 2)
            chair_mat = props.flat_material("chair_mat", (0.35, 0.2, 0.1), roughness=0.5)
            props.build_chair(origin.z, Vector((hips.x, hips.y, 0.0)), seat_top, fwd, chair_mat)
            info["seat_top_m"] = round(seat_top, 3)

    shot_lights = sets.build_lights(origin, fwd, right, shot["lights"])

    cam_spec = shot["camera"]
    lens = float(cam_spec.get("lens", 35))
    if cam_spec.get("fill") is not None and monster is not None:
        mfwd = characters.heading(monster["arm"])
        centre = characters.bone_world_head(monster["arm"], "mixamorig:Spine")
        cam = cameras.new_camera(f"cam_{sid}", lens, centre + mfwd * 3.0)
        cameras.aim_at(cam, cameras.look_target(monster["arm"], "mixamorig:Spine", f"look_{sid}"))
        scene.frame_set(mid)
        bpy.context.view_layer.update()
        achieved, history = cameras.frame_to_fill(scene, cam, monster["meshes"], centre, mfwd,
                                                  config.MONSTER_HEIGHT_M, float(cam_spec["fill"]), lens)
        info["monster_fill"] = round(achieved, 3)
        info["monster_fill_iterations"] = history
        if achieved < config.MONSTER_MIN_FILL:
            ctx.warn(sid, f"monster fills only {achieved:.0%} of frame height "
                          f"(minimum {config.MONSTER_MIN_FILL:.0%}); use a tighter lens")
        fwd_cam = mfwd
    else:
        location = cameras.camera_location(origin, right, fwd, cam_spec.get("offset", [0.3, 2.6, 1.2]))
        cam = cameras.new_camera(f"cam_{sid}", lens, location)
        if cam_spec.get("aim_height") is not None:
            aim_empty = props.make_empty(f"look_{sid}", origin + Vector((0, 0, float(cam_spec["aim_height"]))))
            cameras.aim_at(cam, aim_empty)
        else:
            aim = hero["arm"] if hero is not None else monster["arm"]
            bone = "mixamorig:Head" if hero is not None else "mixamorig:Spine"
            cameras.aim_at(cam, cameras.look_target(aim, bone, f"look_{sid}"))
        fwd_cam = fwd
    cameras.apply_move(cam, cam_spec.get("move", "static"), (f0, f1), rng, fwd_cam, right)

    sprint_dir = Vector((0.0, -1.0, 0.0))  # Mixamo heading here is -Y
    if sid.startswith("S1") and hero is not None:
        # Fix 3a: 45mm chest-up push-in. The phone stays the IK-solved prop above
        # (hand miss 0.0 m); the patch's bone-parented phone would inherit the
        # armature's 0.005 object scale and render microscopic.
        patch.stage_shot1_phone_and_camera(hero["arm"], cam, start_f=f0, end_f=f1,
                                           origin=origin, right=right, fwd=fwd,
                                           attach_phone=False)
        info["patch_s1_45mm"] = True
    elif parallax == "vault" and hero is not None:
        # Fix 1: hero + camera + lights translate at run speed through the corridor.
        patch.animate_forward_sprint(hero["root"], cam, start_f=f0, end_f=f1,
                                     speed_mps=float(shot.get("sprint_speed", 5.0)),
                                     direction=sprint_dir, also_move=shot_lights)
        info["patch_sprint_mps"] = float(shot.get("sprint_speed", 5.0))
    elif parallax == "street" and hero is not None and monster is not None:
        # Fix 3b + Fix 1: 2.3 m separation, 28mm diagonal, forward sprint.
        patch.stage_shot3_chase_separation(hero["root"], monster["root"], cam,
                                           start_f=f0, end_f=f1, separation_m=2.3,
                                           speed_mps=float(shot.get("sprint_speed", 5.2)),
                                           origin=origin, right=right, fwd=fwd,
                                           also_move=shot_lights,
                                           sprint_direction=sprint_dir)
        info["patch_chase_separation_m"] = 2.3

    if shot.get("hud"):
        vfx_hud.add_hud_pill(cam, shot["hud"], ctx.aspect)
    if shot.get("caption"):
        # Fix 2: non-boxed lower-third caption, sized/placed for this shot's lens
        # so it sits at v=0.28 (above the Shorts UI) at any focal length.
        depth = 1.2
        half_h = depth * (config.CAMERA_SENSOR_HEIGHT_MM / 2.0) / cam.data.lens
        centre_v = 0.28
        text = shot["caption"]
        font_size = min(0.05 * 2.0 * half_h,
                        0.86 * 2.0 * half_h * ctx.aspect / max(1, len(text)) / 0.68)
        patch.add_lower_third_caption(cam, text, start_f=f0, end_f=f1, distance=depth,
                                      y_offset=(2.0 * centre_v - 1.0) * half_h,
                                      font_size=font_size,
                                      collection_name=f"HUD_Captions_{index}")
        info["caption_band_v"] = centre_v
        info["caption_font_m"] = round(font_size, 4)

    scene.timeline_markers.new(sid, frame=f0).camera = cam
    ctx.world_shots.append({"hdri": asset_finder.pick_hdri(ctx.assets["hdris"], shot.get("sky", "other")),
                            "frames": (f0, f1)})
    ctx.report[sid] = info


def _linear(node_tree) -> None:
    ad = node_tree.animation_data
    if ad and ad.action:
        for fc in compat_bpy.fcurves_of(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
