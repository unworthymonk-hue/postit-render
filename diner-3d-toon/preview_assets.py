"""
ToonCraft 3D-EEVEE Studio — Local Asset Preview Generator
Renders 4-angle character turnarounds, close-up face/eye sheets, and character-free lit 3D worlds
locally in Blender 3.6 - 4.5+:
  blender --background --python preview_assets.py -- --res 1080p
"""
import argparse
import math
import os
import sys
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from studio.eevee_lighting_rig import (
    configure_eevee_and_compositor,
    setup_world_ambient,
    add_cinema_light,
)
from studio.toon_character_rig import build_toon_character, set_eyelid_mood
from studio.toon_world_kit import build_rainy_street_set, build_midnight_diner_set
from studio.cinema_camera_rig import create_cinema_camera


def parse_cli_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Render ToonCraft 3D-EEVEE Asset Previews")
    parser.add_argument("--res", choices=["720p", "1080p"], default="1080p")
    parser.add_argument("--out_dir", default="out/previews")
    return parser.parse_args(argv)


def render_still(scene, cam_obj, filepath):
    scene.camera = cam_obj
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.abspath(filepath)
    bpy.ops.render.render(write_still=True)


def build_previews():
    args = parse_cli_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    width, height = (1280, 720) if args.res == "720p" else (1920, 1080)
    configure_eevee_and_compositor(scene, width=width, height=height, fps=30, frame_start=1, frame_end=1, samples=32)
    setup_world_ambient(scene, color=(0.014, 0.026, 0.056), strength=0.14)

    os.makedirs(args.out_dir, exist_ok=True)
    cam_col = bpy.data.collections.new("Preview_Cameras")
    scene.collection.children.link(cam_col)

    # 1. Character-free lit 3D world previews
    build_rainy_street_set(origin=(0.0, 0.0, 0.0), frame_end=1)
    build_midnight_diner_set(origin=(40.0, 0.0, 0.0))

    cam_street, _ = create_cinema_camera(
        "Prev_RainyStreet",
        location=(2.2, -3.2, 1.15),
        target_loc=(-1.7, 3.8, 1.15),
        lens=36.0,
        use_dof=True,
        fstop=3.2,
        collection=cam_col,
    )
    render_still(scene, cam_street, os.path.join(args.out_dir, "world_rainy_street.png"))

    cam_diner, _ = create_cinema_camera(
        "Prev_MidnightDiner",
        location=(39.65, -2.55, 1.28),
        target_loc=(40.05, 0.25, 1.06),
        lens=34.0,
        use_dof=True,
        fstop=3.6,
        collection=cam_col,
    )
    render_still(scene, cam_diner, os.path.join(args.out_dir, "world_midnight_diner.png"))

    # 2. Studio turntable stage at X=+80m for character turnarounds & face close-ups
    stage_col = bpy.data.collections.new("Preview_Turnaround_Stage")
    scene.collection.children.link(stage_col)
    add_cinema_light("KeyLight", "SPOT", (81.8, -2.4, 2.8), (math.radians(52), 0.0, math.radians(35)), (1.0, 0.88, 0.72), 420.0, 55.0, 0.45, 0.35, stage_col)
    add_cinema_light("RimLight", "SPOT", (78.4, 2.2, 2.5), (math.radians(60), 0.0, math.radians(-140)), (0.55, 0.78, 1.0), 360.0, 50.0, 0.50, 0.25, stage_col)

    cast = [
        (
            "kai",
            dict(
                name="Kai_Preview",
                archetype="youth",
                location=(80.0, 0.0, 0.0),
                skin_color=(0.76, 0.50, 0.36),
                jacket_color=(0.08, 0.14, 0.28),
                has_beanie=True,
                beanie_color=(0.78, 0.52, 0.12),
                beanie_stripe_color=(0.06, 0.09, 0.17),
                rim_color=(1.0, 0.76, 0.42),
                right_hand_prop="coffee_cup",
                collection=stage_col,
            ),
            "skeptical",
            1.20,
        ),
        (
            "tall_man",
            dict(
                name="TallMan_Preview",
                archetype="brute",
                location=(80.0, 0.0, 0.0),
                skin_color=(0.56, 0.60, 0.64),
                jacket_color=(0.08, 0.12, 0.09),
                eye_color=(0.95, 0.68, 0.18),
                emissive_eyes=True,
                has_beanie=False,
                has_shearling_collar=True,
                rim_color=(1.0, 0.72, 0.42),
                collection=stage_col,
            ),
            "angry_v",
            1.68,
        ),
    ]

    angles = [("front_34", -0.55), ("side_left", -1.57), ("back_34", -2.55), ("side_right", 1.57)]
    for char_id, kwargs, mood, head_z in cast:
        char_col = bpy.data.collections.new(f"Char_{char_id}")
        scene.collection.children.link(char_col)
        kwargs["collection"] = char_col
        rig = build_toon_character(**kwargs)
        set_eyelid_mood(rig, mood, 1)

        for label, yaw in angles:
            dist = 3.2
            cx = 80.0 + math.sin(yaw) * dist
            cy = -math.cos(yaw) * dist
            cam, _ = create_cinema_camera(
                f"Cam_{char_id}_{label}",
                location=(cx, cy, head_z * 0.78),
                target_loc=(80.0, 0.0, head_z * 0.68),
                lens=50.0,
                use_dof=True,
                fstop=2.8,
                focus_target=rig["head"],
                collection=cam_col,
            )
            render_still(scene, cam, os.path.join(args.out_dir, f"{char_id}_{label}.png"))

        cam_face, _ = create_cinema_camera(
            f"Cam_{char_id}_face_closeup",
            location=(80.42, -1.15, head_z + 0.06),
            target_loc=(80.0, 0.0, head_z),
            lens=72.0,
            use_dof=True,
            fstop=2.2,
            focus_target=rig["head"],
            collection=cam_col,
        )
        render_still(scene, cam_face, os.path.join(args.out_dir, f"{char_id}_face_closeup.png"))

        # Hide character before rendering next character
        char_col.hide_render = True
        char_col.hide_viewport = True


if __name__ == "__main__":
    build_previews()
