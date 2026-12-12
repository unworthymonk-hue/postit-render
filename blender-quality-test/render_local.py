#!/usr/bin/env python3
"""
render_local.py — Local Blender CLI Render Orchestrator.

Usage:
    python render_local.py --preview         # Fast 540x960 draft (16 samples) to verify quality & pacing
    python render_local.py --final           # Full 1080x1920 render (48-64 samples) + MP4 mux
    python render_local.py --build-only      # Only builds project.blend for GUI inspection
    python render_local.py --start-frame 1 --end-frame 120
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def find_blender(explicit_path=None):
    if explicit_path and Path(explicit_path).exists():
        return explicit_path
    which = shutil.which("blender")
    if which:
        return which
    candidates = [
        r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 4.3\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe",
        "/Applications/Blender.app/Contents/MacOS/Blender",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    return None


def stitch_ffmpeg(frames_dir, output_mp4, fps=30):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("[render_local] FFmpeg not found in PATH — PNG sequence saved in:", frames_dir)
        print("               Import the PNG sequence into CapCut or install FFmpeg to auto-mux MP4.")
        return False
    pattern = str(Path(frames_dir) / "frame_%04d.png")
    frames = sorted(Path(frames_dir).glob("frame_*.png"))
    if not frames:
        print("[render_local] No frames found in", frames_dir)
        return False
    start_number = int(frames[0].stem.split("_")[1])
    cmd = [
        ffmpeg, "-y",
        "-framerate", str(fps),
        "-start_number", str(start_number),
        "-i", pattern,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "17",
        "-preset", "medium",
        str(output_mp4),
    ]
    print("[render_local] Muxing MP4 via FFmpeg:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print("[render_local] Video ready:", output_mp4)
    return True


def main():
    parser = argparse.ArgumentParser(description="Local Blender 3D Shorts Render Runner")
    parser.add_argument("--blender", help="Explicit path to Blender executable")
    parser.add_argument("--preview", action="store_true", help="Fast 540x960 preview render")
    parser.add_argument("--final", action="store_true", help="Full 1080x1920 studio render")
    parser.add_argument("--build-only", action="store_true", help="Generate .blend without rendering")
    parser.add_argument("--burn-captions", action="store_true", help="Enable 3D burned-in captions")
    parser.add_argument("--start-frame", type=int, default=None)
    parser.add_argument("--end-frame", type=int, default=None)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()

    blender_exe = find_blender(args.blender)
    if not blender_exe:
        print("ERROR: Could not find Blender. Pass --blender '/path/to/blender' or add Blender to PATH.")
        sys.exit(1)

    project_dir = Path(__file__).resolve().parent
    build_script = project_dir / "build_scene.py"
    if not build_script.exists():
        print(f"ERROR: Missing {build_script}")
        sys.exit(1)

    mode = "preview"
    if args.final:
        mode = "final"
    elif args.build_only:
        mode = "build-only"

    frames_dir = project_dir / ("render_preview" if mode == "preview" else "render_final")
    frames_dir.mkdir(exist_ok=True)

    cmd = [
        blender_exe,
        "--background",
        "--python", str(build_script),
        "--",
        "--mode", mode,
        "--output-dir", str(frames_dir),
    ]
    if args.burn_captions:
        cmd.append("--burn-captions")
    if args.start_frame is not None:
        cmd += ["--start-frame", str(args.start_frame)]
    if args.end_frame is not None:
        cmd += ["--end-frame", str(args.end_frame)]

    print("[render_local] Launching Blender:", " ".join(cmd))
    subprocess.run(cmd, check=True)

    if mode in ("preview", "final"):
        out_mp4 = project_dir / f"output_{mode}.mp4"
        stitch_ffmpeg(frames_dir, out_mp4, fps=args.fps)


if __name__ == "__main__":
    main()
