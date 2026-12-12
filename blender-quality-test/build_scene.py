"""
build_scene.py — Master Blender bpy builder for Character & Background Action Preview v3 (10s / 300f).

Shots (ZERO machinery/X-ray/globe — 100% Characters + Environments + Kinetic Action):
  - Shot 1  (F1-F75,   2.5s): Night Bedroom — Hero startled phone recoil + steps back + window alert
  - Shot 2  (F76-F150, 2.5s): Underground Vault (-100M) — Hero full-speed sprint + panicked shoulder glance
  - Shot 3  (F151-F225,2.5s): Wet Neon Tokyo Night Street — Hero sprinting foreground while Monster chases hard
  - Shot 4A (F226-F275,1.7s): Golden-Hour Sunset Beach — Hero in sunglasses lounging & sipping coconut drink
  - Shot 4B (F276-F300,0.8s): Red-Alarm Corridor Smash-Cut — Monster lunging straight into the camera lens!
"""
import argparse
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import bpy

from compat_bpy import (
    get_blender_version,
    configure_eevee,
    configure_output_png,
    setup_compositor_bloom,
    bind_camera_marker,
)
from environments_and_vfx import (
    build_shot1_bedroom_panic,
    build_shot2_vault_sprint,
    build_shot3_tokyo_chase,
    build_shot4a_beach_chill,
    build_shot4b_smashcut,
    build_blender_ref_stage,
)
from hud_and_captions import (
    create_hud_pill,
    export_srt,
    build_burned_captions,
)

FPS = 30
SHOT_PLAN = {
    "S01":  {"start": 1,   "end": 75,  "origin_x": 0.0,   "ref_frame": 38},
    "S02":  {"start": 76,  "end": 150, "origin_x": 120.0, "ref_frame": 115},
    "S03":  {"start": 151, "end": 225, "origin_x": 240.0, "ref_frame": 192},
    "S04A": {"start": 226, "end": 275, "origin_x": 360.0, "ref_frame": 244},
    "S04B": {"start": 276, "end": 300, "origin_x": 480.0, "ref_frame": 292},
}

CAPTION_ENTRIES = [
    (1,   24,  "YOU OPEN"),
    (25,  50,  "THE PHOTO"),
    (51,  75,  "BIG MISTAKE"),
    (76,  104, "YOU RUN"),
    (105, 130, "TO THE VAULT"),
    (131, 150, "BELOW GROUND"),
    (151, 178, "ACROSS TOKYO"),
    (179, 204, "IT'S RIGHT"),
    (205, 225, "BEHIND YOU"),
    (226, 250, "CONGRATS"),
    (251, 275, "YOU SURVIVED"),
    (276, 300, "ALMOST"),
]


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Build & Render Character Action Preview v3")
    parser.add_argument("--mode", choices=["ref-sheets", "preview", "final", "build-only"], default="preview")
    parser.add_argument("--output-dir", default=str(PROJECT_DIR / "render_preview"))
    parser.add_argument("--burn-captions", action="store_true")
    parser.add_argument("--start-frame", type=int, default=1)
    parser.add_argument("--end-frame", type=int, default=300)
    return parser.parse_args(argv)


def setup_world(scene):
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.01, 0.015, 0.025, 1.0)
        bg.inputs["Strength"].default_value = 0.05


def render_reference_sheets(scene, cams, ref_cams, out_dir):
    ref_dir = Path(out_dir)
    ref_dir.mkdir(parents=True, exist_ok=True)
    cam_hero, cam_mon = ref_cams

    configure_eevee(scene, samples=32, width=1600, height=900, fps=FPS, use_motion_blur=False)
    for filename, cam_obj in (("01_ref_hero_turnaround.png", cam_hero), ("02_ref_monster_turnaround.png", cam_mon)):
        scene.timeline_markers.clear()
        scene.camera = cam_obj
        scene.frame_set(1)
        configure_output_png(scene, str(ref_dir / filename))
        bpy.ops.render.render(write_still=True)
        print(f"[ref-sheets] Rendered {filename}")

    configure_eevee(scene, samples=48, width=1080, height=1920, fps=FPS, use_motion_blur=False)
    stills = [
        ("03_ref_shot1_bedroom.png",  cams["S01"],  SHOT_PLAN["S01"]["ref_frame"]),
        ("04_ref_shot2_vault.png",    cams["S02"],  SHOT_PLAN["S02"]["ref_frame"]),
        ("05_ref_shot3_tokyo.png",    cams["S03"],  SHOT_PLAN["S03"]["ref_frame"]),
        ("06_ref_shot4a_beach.png",   cams["S04A"], SHOT_PLAN["S04A"]["ref_frame"]),
        ("07_ref_shot4b_lunge.png",   cams["S04B"], SHOT_PLAN["S04B"]["ref_frame"]),
    ]
    for filename, cam_obj, frame in stills:
        scene.camera = cam_obj
        scene.frame_set(frame)
        configure_output_png(scene, str(ref_dir / filename))
        bpy.ops.render.render(write_still=True)
        print(f"[ref-sheets] Rendered {filename} (frame {frame})")


def build_all(args):
    print(f"[build_scene] Blender {get_blender_version()} | Mode: {args.mode}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    width, height, samples = (540, 960, 24) if args.mode == "preview" else (1080, 1920, 64)
    configure_eevee(scene, samples=samples, width=width, height=height, fps=FPS, use_motion_blur=True)
    setup_world(scene)
    setup_compositor_bloom(scene, threshold=1.35, size=6, mix=-0.35)

    scene.frame_start = int(args.start_frame)
    scene.frame_end = int(args.end_frame)

    cam1  = build_shot1_bedroom_panic(SHOT_PLAN["S01"]["origin_x"],  SHOT_PLAN["S01"]["start"],  SHOT_PLAN["S01"]["end"])
    cam2  = build_shot2_vault_sprint(SHOT_PLAN["S02"]["origin_x"],   SHOT_PLAN["S02"]["start"],  SHOT_PLAN["S02"]["end"])
    cam3  = build_shot3_tokyo_chase(SHOT_PLAN["S03"]["origin_x"],    SHOT_PLAN["S03"]["start"],  SHOT_PLAN["S03"]["end"])
    cam4a = build_shot4a_beach_chill(SHOT_PLAN["S04A"]["origin_x"],  SHOT_PLAN["S04A"]["start"], SHOT_PLAN["S04A"]["end"])
    cam4b = build_shot4b_smashcut(SHOT_PLAN["S04B"]["origin_x"],     SHOT_PLAN["S04B"]["start"], SHOT_PLAN["S04B"]["end"])
    cams = {"S01": cam1, "S02": cam2, "S03": cam3, "S04A": cam4a, "S04B": cam4b}

    ref_cams = build_blender_ref_stage(origin_x=620.0)

    bind_camera_marker(scene, "S01_Bedroom", cam1,  SHOT_PLAN["S01"]["start"])
    bind_camera_marker(scene, "S02_Vault",   cam2,  SHOT_PLAN["S02"]["start"])
    bind_camera_marker(scene, "S03_Tokyo",   cam3,  SHOT_PLAN["S03"]["start"])
    bind_camera_marker(scene, "S04A_Beach",  cam4a, SHOT_PLAN["S04A"]["start"])
    bind_camera_marker(scene, "S04B_Lunge",  cam4b, SHOT_PLAN["S04B"]["start"])
    scene.camera = cam1

    # Clean non-obstructive top-center HUD pills on action beats
    create_hud_pill(cam2, "VAULT -100 M", accent_color=(1.0, 0.65, 0.14),
                    start_frame=SHOT_PLAN["S02"]["start"], end_frame=SHOT_PLAN["S02"]["end"], pop_delay=6)
    create_hud_pill(cam3, "35 KM/H CHASE", accent_color=(0.24, 0.95, 0.80),
                    start_frame=SHOT_PLAN["S03"]["start"], end_frame=SHOT_PLAN["S03"]["end"], pop_delay=6)

    export_srt(str(PROJECT_DIR / "captions.srt"), CAPTION_ENTRIES, fps=FPS)

    if args.burn_captions:
        shot_map = [
            (SHOT_PLAN["S01"]["start"],  SHOT_PLAN["S01"]["end"],  cam1),
            (SHOT_PLAN["S02"]["start"],  SHOT_PLAN["S02"]["end"],  cam2),
            (SHOT_PLAN["S03"]["start"],  SHOT_PLAN["S03"]["end"],  cam3),
            (SHOT_PLAN["S04A"]["start"], SHOT_PLAN["S04A"]["end"], cam4a),
            (SHOT_PLAN["S04B"]["start"], SHOT_PLAN["S04B"]["end"], cam4b),
        ]
        build_burned_captions(shot_map, CAPTION_ENTRIES)

    blend_path = PROJECT_DIR / "character_action_preview_v3.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[build_scene] Saved Blender project: {blend_path}")

    if args.mode == "ref-sheets":
        render_reference_sheets(scene, cams, ref_cams, args.output_dir)
    elif args.mode in ("preview", "final"):
        out_dir = Path(args.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        configure_output_png(scene, str(out_dir / "frame_"))
        print(f"[build_scene] Rendering frames {scene.frame_start}-{scene.frame_end} ({width}x{height} @ {samples} spp)...")
        bpy.ops.render.render(animation=True)
        print(f"[build_scene] Render complete -> {out_dir}")


if __name__ == "__main__":
    build_all(parse_args())
