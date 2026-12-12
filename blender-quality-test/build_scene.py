"""build_scene.py — builds the 8-second Quality Test Preview in Blender 4.2 - 5.3+.

Run via render_local.py, or directly:
    blender --background --python build_scene.py -- --mode preview --output-dir render_preview
Modes: preview (540x960, 16 samples) | final (1080x1920, 48 samples) | build-only (saves project.blend)
"""
import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector

PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR))

import compat_bpy as C  # noqa: E402
import materials_and_lighting as ML  # noqa: E402
import environments_and_vfx as E  # noqa: E402
import characters_and_rigs as CH  # noqa: E402
import hud_and_captions as HUD  # noqa: E402

FPS = 30
HIT = 202  # shatter frame in shot 4

SHOTS = {
    "S01": {"start": 1, "end": 60, "x": 0.0, "lens": 45.0},
    "S02": {"start": 61, "end": 120, "x": 120.0, "lens": 50.0},
    "S03": {"start": 121, "end": 180, "x": 240.0, "lens": 50.0},
    "S04": {"start": 181, "end": 240, "x": 360.0, "lens": 28.0},
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", default="preview", choices=["preview", "final", "build-only"])
    p.add_argument("--output-dir", default=str(PROJECT_DIR / "render_preview"))
    p.add_argument("--burn-captions", action="store_true")
    p.add_argument("--start-frame", type=int, default=None)
    p.add_argument("--end-frame", type=int, default=None)
    return p.parse_args(argv)


def setup_world(scene):
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    nt = getattr(world, "node_tree", None)
    bg = nt.nodes.get("Background") if nt else None
    if bg is not None:
        bg.inputs["Color"].default_value = (0.004, 0.005, 0.012, 1.0)
        bg.inputs["Strength"].default_value = 0.05
    else:
        world.color = (0.004, 0.005, 0.012)


# -------------------------------------------------------------- shots
def build_shot_1(sh):
    ox, f0, f1 = sh["x"], sh["start"], sh["end"]
    E.build_night_room((ox, 0.0, 0.0))
    hero = CH.build_hero((ox, 0.5, 0.0), PROJECT_DIR)
    phone = CH.attach_phone(hero)
    CH.animate_hero_phone(hero, phone, f0, f1)
    lights = ML.lights_night_room((ox, 0.0, 0.0), hero, phone)
    CH.animate_phone_glow(phone, lights["phone_key"], f0, f1)

    cam = E.make_camera("Cam_S01", sh["lens"], (ox + 0.12, -1.75, 1.28))
    E.animate_camera(cam, f0, f1, E.lerp_fn((ox + 0.12, -1.75, 1.28), (ox + 0.04, -1.30, 1.32)),
                     lambda u: Vector((ox, 0.45, 1.30)))
    C.add_camera_shake(cam, f0, f1, strength=0.008, scale=6.0)
    return cam


def build_shot_2(sh):
    ox, f0, f1 = sh["x"], sh["start"], sh["end"]
    origin = (ox, 0.0, 0.0)
    g = E.build_globe_set(origin, f0, f1)
    cam = E.make_camera("Cam_S02", sh["lens"], (ox, -15.0, 1.0))
    pos, tgt = E.orbit_fns(origin, 15.0, 12.5, -90.0 - 16.0, -90.0 + 16.0, 1.0, 0.8)
    E.animate_camera(cam, f0, f1, pos, tgt)

    mid = g["arc_mid"]
    callout = HUD.make_badge("S2_Callout", "35 KM/H", None, (mid.x + 0.6, mid.y - 0.8, mid.z + 1.3),
                             1.7, 0.4, (1.0, 0.25, 0.18), face_cam=cam)
    HUD.pop_in(callout, f0 + 22)
    return cam


def build_shot_3(sh):
    ox, f0, f1 = sh["x"], sh["start"], sh["end"]
    origin = (ox, 0.0, 0.0)
    x = E.build_xray_set(origin, f0, f1)
    center = (ox, 0.0, 1.2)
    cam = E.make_camera("Cam_S03", sh["lens"], (ox, -7.5, 1.5))
    pos, tgt = E.orbit_fns(center, 7.5, 6.6, -90.0 - 19.0, -90.0 + 19.0, 1.5, 1.3)
    E.animate_camera(cam, f0, f1, pos, tgt)
    HUD.hud_pill(cam, "S3_HUD", "1,000 SPINS/SEC", (0.27, 0.95, 0.78), f0 + 3)
    return cam


def build_shot_4(sh):
    ox, f0, f1 = sh["x"], sh["start"], sh["end"]
    E.build_corridor_set((ox, 0.0, 0.0), f0, f1, HIT)
    monster = CH.build_monster((ox, 4.0, 0.0), PROJECT_DIR)
    CH.animate_monster_burst(monster, f0, HIT, f1, y_back=4.0, y_front=1.4)

    cam = E.make_camera("Cam_S04", sh["lens"], (ox + 0.35, -4.2, 0.5))
    E.animate_camera(cam, f0, f1, E.lerp_fn((ox + 0.35, -4.2, 0.5), (ox + 0.10, -1.8, 0.65)),
                     E.lerp_fn((ox, 2.5, 1.4), (ox, 3.0, 1.5)))
    C.add_camera_shake(cam, f0, f1, strength=0.006, scale=5.0)
    E.add_impact_shake(cam, HIT, HIT + 30, strength=0.032, scale=2.2, blend_out=14)
    return cam


# -------------------------------------------------------------- main
def main():
    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    preview = args.mode != "final"
    width, height, samples = (540, 960, 16) if preview else (1080, 1920, 48)
    C.configure_eevee(scene, samples=samples, width=width, height=height, fps=FPS, use_motion_blur=True)
    C.setup_compositor_bloom(scene, threshold=1.0, size=7, mix=0.0)
    setup_world(scene)
    scene.frame_start = 1
    scene.frame_end = 240

    cams = []
    for key, fn in (("S01", build_shot_1), ("S02", build_shot_2), ("S03", build_shot_3), ("S04", build_shot_4)):
        sh = SHOTS[key]
        cam = fn(sh)
        C.bind_camera_marker(scene, f"CUT_{key}", cam, sh["start"])
        cams.append((cam, sh["start"], sh["end"]))
    scene.camera = cams[0][0]

    HUD.write_srt(str(PROJECT_DIR / "captions.srt"))
    if args.burn_captions:
        HUD.burn_captions(cams)

    bpy.ops.wm.save_as_mainfile(filepath=str(PROJECT_DIR / "project.blend"))
    print("[build_scene] Saved project.blend")
    if args.mode == "build-only":
        return

    if args.start_frame is not None:
        scene.frame_start = args.start_frame
    if args.end_frame is not None:
        scene.frame_end = args.end_frame
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    C.configure_output_png(scene, str(out_dir / "frame_"))
    bpy.ops.render.render(animation=True)
    print("[build_scene] Render complete:", out_dir)


main()
