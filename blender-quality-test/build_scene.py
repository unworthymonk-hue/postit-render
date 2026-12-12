"""
build_scene.py — Master Blender bpy builder for Quality Test Preview v2.

Modes:
    --mode ref-sheets  -> Renders 6 real Blender PNG reference stills (Hero & Monster turnarounds + 4 shot stills) in ~10s!
    --mode preview     -> Fast 540x960 240-frame animation draft (24 samples)
    --mode final       -> Full 1080x1920 studio animation (64 samples)
    --mode build-only  -> Saves quality_test_preview_v2.blend for GUI inspection without rendering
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
    build_shot1_night_room,
    build_shot2_globe,
    build_shot3_xray_cutaway,
    build_shot4_corridor_breach,
    build_blender_ref_stage,
)
from hud_and_captions import (
    create_hud_pill,
    export_srt,
    build_burned_captions,
)

FPS = 30
SHOT_PLAN = {
    "S01": {"start": 1,   "end": 60,  "origin_x": 0.0,   "ref_frame": 39},
    "S02": {"start": 61,  "end": 120, "origin_x": 120.0, "ref_frame": 98},
    "S03": {"start": 121, "end": 180, "origin_x": 240.0, "ref_frame": 152},
    "S04": {"start": 181, "end": 240, "origin_x": 360.0, "ref_frame": 212},
}

CAPTION_ENTRIES = [
    (1,   20,  "YOUR PHONE"),
    (21,  40,  "LIGHTS UP"),
    (41,  60,  "IN THE DARK"),
    (61,  90,  "IT ALREADY"),
    (91,  120, "FOUND YOU"),
    (121, 150, "ONE THOUSAND"),
    (151, 180, "SPINS PER SEC"),
    (181, 204, "NOTHING"),
    (205, 240, "CAN STOP IT"),
]


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Build & Render Quality Test Preview v2")
    parser.add_argument("--mode", choices=["ref-sheets", "preview", "final", "build-only"], default="preview")
    parser.add_argument("--output-dir", default=str(PROJECT_DIR / "render_preview"))
    parser.add_argument("--burn-captions", action="store_true")
    parser.add_argument("--start-frame", type=int, default=1)
    parser.add_argument("--end-frame", type=int, default=240)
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
    """Renders 6 actual Blender PNG stills (2 character 3-angle turnarounds + 4 scene stills)."""
    ref_dir = Path(out_dir)
    ref_dir.mkdir(parents=True, exist_ok=True)
    cam_hero, cam_mon = ref_cams

    # 1) 16:9 Character Turnaround Stills right out of Blender
    configure_eevee(scene, samples=32, width=1600, height=900, fps=FPS, use_motion_blur=False)
    for filename, cam_obj in (("01_ref_hero_turnaround.png", cam_hero), ("02_ref_monster_turnaround.png", cam_mon)):
        scene.timeline_markers.clear()
        scene.camera = cam_obj
        scene.frame_set(1)
        configure_output_png(scene, str(ref_dir / filename))
        bpy.ops.render.render(write_still=True)
        print(f"[ref-sheets] Rendered {filename}")

    # 2) 9:16 Scene Stills for all 4 Shots
    configure_eevee(scene, samples=48, width=1080, height=1920, fps=FPS, use_motion_blur=False)
    shot_stills = [
        ("03_ref_shot1_nightroom.png", cams["S01"], SHOT_PLAN["S01"]["ref_frame"]),
        ("04_ref_shot2_globe.png",     cams["S02"], SHOT_PLAN["S02"]["ref_frame"]),
        ("05_ref_shot3_xray.png",      cams["S03"], SHOT_PLAN["S03"]["ref_frame"]),
        ("06_ref_shot4_breach.png",    cams["S04"], SHOT_PLAN["S04"]["ref_frame"]),
    ]
    for filename, cam_obj, frame in shot_stills:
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
    setup_compositor_bloom(scene, threshold=1.30, size=6, mix=-0.35)

    scene.frame_start = int(args.start_frame)
    scene.frame_end = int(args.end_frame)

    # Build the 4 isolated benchmark shots
    cam1 = build_shot1_night_room(SHOT_PLAN["S01"]["origin_x"], SHOT_PLAN["S01"]["start"], SHOT_PLAN["S01"]["end"])
    cam2 = build_shot2_globe(SHOT_PLAN["S02"]["origin_x"], SHOT_PLAN["S02"]["start"], SHOT_PLAN["S02"]["end"])
    cam3 = build_shot3_xray_cutaway(SHOT_PLAN["S03"]["origin_x"], SHOT_PLAN["S03"]["start"], SHOT_PLAN["S03"]["end"])
    cam4 = build_shot4_corridor_breach(SHOT_PLAN["S04"]["origin_x"], SHOT_PLAN["S04"]["start"], SHOT_PLAN["S04"]["end"])
    cams = {"S01": cam1, "S02": cam2, "S03": cam3, "S04": cam4}

    # Build Blender Studio Turnaround Stage (X = 520m)
    ref_cams = build_blender_ref_stage(origin_x=520.0)

    # Bind hard camera cuts via timeline markers
    bind_camera_marker(scene, "S01_NightRoom", cam1, SHOT_PLAN["S01"]["start"])
    bind_camera_marker(scene, "S02_Globe",     cam2, SHOT_PLAN["S02"]["start"])
    bind_camera_marker(scene, "S03_XRay",      cam3, SHOT_PLAN["S03"]["start"])
    bind_camera_marker(scene, "S04_Corridor",  cam4, SHOT_PLAN["S04"]["start"])
    scene.camera = cam1

    # Add zero-spike obsidian + glowing neon border HUD pills
    create_hud_pill(cam2, "TARGET LOCKED", accent_color=(1.0, 0.22, 0.20),
                    start_frame=SHOT_PLAN["S02"]["start"], end_frame=SHOT_PLAN["S02"]["end"], pop_delay=6)
    create_hud_pill(cam3, "1,000 SPINS/SEC", accent_color=(0.24, 0.95, 0.80),
                    start_frame=SHOT_PLAN["S03"]["start"], end_frame=SHOT_PLAN["S03"]["end"], pop_delay=5)
    create_hud_pill(cam4, "BREACH DETECTED", accent_color=(1.0, 0.16, 0.20),
                    start_frame=SHOT_PLAN["S04"]["start"] + 16, end_frame=SHOT_PLAN["S04"]["end"], pop_delay=0)

    # Export CapCut-ready SRT
    export_srt(str(PROJECT_DIR / "captions.srt"), CAPTION_ENTRIES, fps=FPS)

    # Optional razor-sharp 3D burned-in captions
    if args.burn_captions:
        shot_map = [
            (SHOT_PLAN["S01"]["start"], SHOT_PLAN["S01"]["end"], cam1),
            (SHOT_PLAN["S02"]["start"], SHOT_PLAN["S02"]["end"], cam2),
            (SHOT_PLAN["S03"]["start"], SHOT_PLAN["S03"]["end"], cam3),
            (SHOT_PLAN["S04"]["start"], SHOT_PLAN["S04"]["end"], cam4),
        ]
        build_burned_captions(shot_map, CAPTION_ENTRIES)

    # Save inspectable .blend file
    blend_path = PROJECT_DIR / "quality_test_preview_v2.blend"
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
