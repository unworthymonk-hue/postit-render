"""
ToonCraft 3D-EEVEE Studio — Mode A 10-Second Demo (The Midnight Diner 3D-Toon)
Run locally in Blender 3.6 - 4.5+:
  blender --background --python build_demo_10s.py -- --render --res 1080p --aspect 9:16
  blender --background --python build_demo_10s.py -- --render --res 4k --aspect 16:9
"""
import argparse
import json
import math
import os
import sys
import bpy

# Ensure local studio/ module path resolves when launched from Blender
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from studio.eevee_lighting_rig import configure_eevee_and_compositor, setup_world_ambient
from studio.toon_character_rig import (
    build_toon_character,
    set_eyelid_mood,
    animate_eye_glance,
    animate_lip_sync,
    animate_blinks_and_breath,
    animate_walk_and_hold,
    pose_seated_booth,
    animate_sip_drink,
    animate_table_slam,
)
from studio.toon_world_kit import (
    build_rainy_street_set,
    build_midnight_diner_set,
    build_chapter_card_slate,
)
from studio.cinema_camera_rig import (
    create_cinema_camera,
    animate_camera_move,
    add_damped_impact_shake,
    bind_camera_to_frame,
)


def parse_cli_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build/Render ToonCraft 3D-EEVEE Demo10s")
    parser.add_argument("--render", action="store_true", help="Render MP4 animation immediately")
    parser.add_argument("--res", choices=["1080p", "4k"], default="1080p")
    parser.add_argument("--aspect", choices=["9:16", "16:9"], default="9:16")
    parser.add_argument("--out", default="out/demo_10s.mp4")
    return parser.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def write_sfx_manifest():
    os.makedirs("public", exist_ok=True)
    manifest = {
        "fps": 30,
        "cues": [
            {"frame": 1, "timestamp_sec": 0.0, "sfx_type": "night_rain_street_ambience", "volume": 0.45},
            {"frame": 97, "timestamp_sec": 3.23, "sfx_type": "diner_rain_on_window_bed", "volume": 0.35},
            {"frame": 148, "timestamp_sec": 4.93, "sfx_type": "heavy_table_slam_impact", "volume": 0.88},
            {"frame": 269, "timestamp_sec": 8.97, "sfx_type": "cinema_sub_bass_boom", "volume": 0.82},
        ],
    }
    with open("public/sfx_cues.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)


def build_demo():
    args = parse_cli_args()
    clear_scene()
    scene = bpy.context.scene

    if args.aspect == "9:16":
        width, height = (2160, 3840) if args.res == "4k" else (1080, 1920)
    else:
        width, height = (3840, 2160) if args.res == "4k" else (1920, 1080)

    configure_eevee_and_compositor(scene, width=width, height=height, fps=30, frame_start=1, frame_end=300, samples=48)
    setup_world_ambient(scene, color=(0.014, 0.026, 0.056), strength=0.14)

    # 1. Build 3 Isolated 3D Sets in One Clean Scene
    col_street = build_rainy_street_set(origin=(0.0, 0.0, 0.0), frame_end=96)
    col_diner = build_midnight_diner_set(origin=(40.0, 0.0, 0.0))
    col_card = build_chapter_card_slate(origin=(80.0, 0.0, 0.0), chapter_label="EPISODE I", title="THE MIDNIGHT DINER", start_frame=269)

    # 2. Shot 1 Cast (Rainy Street, f1-96)
    kai_st = build_toon_character(
        name="Kai_Street",
        archetype="youth",
        location=(-1.9, 5.2, 0.14),
        skin_color=(0.76, 0.50, 0.36),
        jacket_color=(0.08, 0.14, 0.28),
        has_beanie=True,
        beanie_color=(0.78, 0.52, 0.12),
        beanie_stripe_color=(0.06, 0.09, 0.17),
        rim_color=(1.0, 0.76, 0.42),
        right_hand_prop="coffee_cup",
        collection=col_street,
    )
    tall_st = build_toon_character(
        name="TallMan_Street",
        archetype="brute",
        location=(-2.2, 8.8, 0.14),
        rotation_z=0.0,
        skin_color=(0.56, 0.60, 0.64),
        jacket_color=(0.08, 0.12, 0.09),
        eye_color=(0.95, 0.68, 0.18),
        emissive_eyes=True,
        has_beanie=False,
        has_shearling_collar=True,
        rim_color=(1.0, 0.28, 0.36),
        collection=col_street,
    )
    animate_walk_and_hold(kai_st, (-1.9, 5.2, 0.14), (-1.75, 0.2, 0.14), 1, 96, hold_right=True)
    set_eyelid_mood(kai_st, "deadpan", 1)
    set_eyelid_mood(tall_st, "angry_v", 1)
    animate_blinks_and_breath(kai_st, 1, 96, blink_offset=14)
    animate_blinks_and_breath(tall_st, 1, 96, blink_offset=46)

    # 3. Shot 2 & 3 Cast (Midnight Diner Booth at X=+40m, f97-268)
    kai_dn = build_toon_character(
        name="Kai_Diner",
        archetype="youth",
        location=(38.96, 0.15, 0.0),
        rotation_z=math.pi * 0.5,  # Facing +X toward Tall Man across table!
        skin_color=(0.76, 0.50, 0.36),
        jacket_color=(0.08, 0.14, 0.28),
        has_beanie=True,
        beanie_color=(0.78, 0.52, 0.12),
        beanie_stripe_color=(0.06, 0.09, 0.17),
        rim_color=(1.0, 0.78, 0.46),
        right_hand_prop="coffee_cup",
        collection=col_diner,
    )
    tall_dn = build_toon_character(
        name="TallMan_Diner",
        archetype="brute",
        location=(41.04, 0.15, 0.0),
        rotation_z=-math.pi * 0.5,  # Facing -X toward Kai!
        skin_color=(0.56, 0.60, 0.64),
        jacket_color=(0.08, 0.12, 0.09),
        eye_color=(0.95, 0.68, 0.18),
        emissive_eyes=True,
        has_beanie=False,
        has_shearling_collar=True,
        rim_color=(1.0, 0.72, 0.42),
        collection=col_diner,
    )
    pose_seated_booth(kai_dn, 97, lean_forward_rad=0.0)
    pose_seated_booth(tall_dn, 97, lean_forward_rad=0.20)
    set_eyelid_mood(kai_dn, "deadpan", 97)
    set_eyelid_mood(tall_dn, "angry_v", 97)
    animate_blinks_and_breath(kai_dn, 97, 268, blink_offset=19)
    animate_blinks_and_breath(tall_dn, 97, 268, blink_offset=54)

    # Shot 2 Action: Kai calmly sips coffee while Tall Man slams table at f148!
    animate_sip_drink(kai_dn, 118)
    animate_lip_sync(tall_dn, 104, 140, step=7)
    animate_table_slam(tall_dn, impact_frame=148)
    animate_lip_sync(tall_dn, 158, 198, step=7)

    # Shot 3 OTS Reaction Action: Kai eye-lead glance -> skeptical cocked brow -> deadpan line
    animate_eye_glance(kai_dn, 211, 217, from_x=0.0, to_x=0.015, to_z=0.004)
    set_eyelid_mood(kai_dn, "skeptical", 217)
    animate_lip_sync(kai_dn, 223, 260, step=7)

    # 4. Side-Angle, 3/4 Diagonal & Over-The-Shoulder 3D Cinema Cameras!
    cam_col = bpy.data.collections.new("Cinema_Cameras")
    scene.collection.children.link(cam_col)

    # Cam 1: Low 3/4 Side-Diagonal Street Tracking (ZERO flat wall!)
    cam1, aim1 = create_cinema_camera(
        "Cam1_DiagonalStreet",
        location=(2.2, -3.2, 1.15),
        target_loc=(-1.7, 3.8, 1.15),
        lens=36.0,
        use_dof=True,
        fstop=3.2,
        focus_target=kai_st["head"],
        collection=cam_col,
    )
    animate_camera_move(cam1, aim1, (2.2, -3.2, 1.15), (1.35, -2.1, 1.08), (-1.8, 4.2, 1.15), (-1.75, 0.5, 1.08), 1, 96)

    # Cam 2: Side-Aisle 3/4 Diner Booth Drift + Damped Impact Shake on Table Slam (f148)
    cam2, aim2 = create_cinema_camera(
        "Cam2_SideAisleBooth",
        location=(39.65, -2.55, 1.28),
        target_loc=(40.05, 0.25, 1.06),
        lens=34.0,
        use_dof=True,
        fstop=3.6,
        collection=cam_col,
    )
    animate_camera_move(cam2, aim2, (39.55, -2.65, 1.30), (39.82, -2.25, 1.24), (40.02, 0.25, 1.06), (40.08, 0.22, 1.04), 97, 204)
    add_damped_impact_shake(cam2, impact_frame=148, strength=0.06, duration=10)

    # Cam 3: True 3D Over-The-Shoulder (OTS) Close-Up on Kai past Tall Man's blurred foreground shoulder!
    cam3, aim3 = create_cinema_camera(
        "Cam3_OTS_Reaction",
        location=(41.48, -0.52, 1.32),
        target_loc=(39.02, 0.15, 1.16),
        lens=64.0,
        use_dof=True,
        fstop=2.0,
        focus_target=kai_dn["head"],
        collection=cam_col,
    )
    animate_camera_move(cam3, aim3, (41.50, -0.52, 1.32), (41.22, -0.44, 1.29), (39.02, 0.15, 1.16), (39.00, 0.15, 1.17), 205, 268)

    # Cam 4: Static Orthographic Luxury Chapter Card
    cam4, _ = create_cinema_camera(
        "Cam4_ChapterCard",
        location=(80.0, -3.5, 0.0),
        target_loc=(80.0, 0.0, 0.0),
        ortho=True,
        ortho_scale=4.2 if args.aspect == "9:16" else 6.8,
        collection=cam_col,
    )

    scene.camera = cam1
    bind_camera_to_frame(scene, cam1, 1)
    bind_camera_to_frame(scene, cam2, 97)
    bind_camera_to_frame(scene, cam3, 205)
    bind_camera_to_frame(scene, cam4, 269)

    write_sfx_manifest()
    os.makedirs("out", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("out/midnight_diner_demo.blend"))

    if args.render:
        scene.render.filepath = os.path.abspath(args.out)
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    build_demo()
