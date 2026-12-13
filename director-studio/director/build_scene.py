"""Batch entry point. Builds a whole Shorts plan into one .blend, and renders it when asked.

Run headless from the project root (the same command the GitHub farm uses):
    blender -b --factory-startup -P director/build_scene.py -- --mode preview --render
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy  # noqa: E402

import asset_finder  # noqa: E402
import compat_bpy  # noqa: E402
import config  # noqa: E402
import shots  # noqa: E402
import sets  # noqa: E402
import look  # noqa: E402
import vfx_hud  # noqa: E402


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mode", choices=sorted(config.PRESETS), default="preview")
    p.add_argument("--plan", default=str(config.PLANS_DIR / "preview_10s.json"))
    p.add_argument("--out", default=str(config.OUTPUT_DIR))
    p.add_argument("--render", action="store_true", help="render PNG frames (needs a GPU or EGL/Xvfb)")
    p.add_argument("--save-blend", action="store_true", help="also save the built scene as .blend")
    p.add_argument("--no-look", action="store_true", help="skip the AgX / HDRI-split / material look")
    p.add_argument("--frames", nargs=2, type=int, metavar=("START", "END"),
                   help="render only this frame range (e.g. 150 150 for one still)")
    return p.parse_args(argv)


def configure_render(scene, mode: str) -> None:
    preset = config.PRESETS[mode]
    scene.render.resolution_x = preset["width"]
    scene.render.resolution_y = preset["height"]
    scene.render.resolution_percentage = 100
    compat_bpy.set_fps(scene, config.FPS)
    scene.render.engine = compat_bpy.eevee_engine_id()
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    eevee = scene.eevee
    eevee.taa_render_samples = preset["samples"]
    if hasattr(eevee, "use_motion_blur"):
        eevee.use_motion_blur = False


def main() -> int:
    args = parse_args()
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    assets = asset_finder.find_assets()

    problems = asset_finder.validate_plan(assets, plan)
    if problems:
        print("BUILD BLOCKED. Fix these library items and run again:")
        for line in problems:
            print("  - " + line)
        return 2
    for line in asset_finder.describe(assets):
        print(line)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    configure_render(scene, args.mode)
    ctx = shots.Context(scene, plan, assets, args.mode)

    for index, shot in enumerate(plan["shots"]):
        print(f"[build] {shot['id']} frames {shot['frames']}")
        shots.build_shot(index, shot, ctx)

    sets.build_world(scene, ctx.world_shots)
    look_report = None if args.no_look else look.apply(scene)
    if look_report and not look_report["world_chain_intact"]:
        print("[WARN] world sky chain is not intact after the look split; sky switching may fail")
    preset = config.PRESETS[args.mode]
    vfx_hud.setup_compositor(scene, preset["width"], preset["height"], grade=not args.no_look)
    last_frame = max(s["frames"][1] for s in plan["shots"])
    scene.frame_start = 1
    scene.frame_end = last_frame
    if args.frames:
        scene.frame_start, scene.frame_end = args.frames
    scene.frame_set(scene.frame_start)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "diagnostics.json").write_text(json.dumps(
        {"mode": args.mode, "plan": plan.get("name"), "frames": last_frame,
         "look": look_report, "shots": ctx.report, "warnings": ctx.warnings}, indent=2),
        encoding="utf-8")
    print(f"[build] {len(plan['shots'])} shots, {last_frame} frames, {len(ctx.warnings)} warnings")

    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{plan.get('name', 'short')}_{args.mode}.blend"))
    if args.render:
        frames_dir = out / "frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(frames_dir / "f_")
        bpy.ops.render.render(animation=True)
        print(f"[render] PNG frames in {frames_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
