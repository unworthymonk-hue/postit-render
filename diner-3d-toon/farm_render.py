"""Farm chunk renderer: build demo scene, render frame range as PNGs 540x960.
Usage: blender -b --factory-startup -P farm_render.py -- --frames START END --out OUTDIR
OUTDIR is relative to director-studio root (cwd when render.sh runs); frames go to OUTDIR/frames/f_####.png
"""
import os, runpy, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
start, end, out = 1, 300, "out/preview"
i = 0
while i < len(argv):
    if argv[i] == "--frames":
        start, end = int(argv[i+1]), int(argv[i+2]); i += 3
    elif argv[i] == "--out":
        out = argv[i+1]; i += 2
    else:
        i += 1

here = os.path.dirname(os.path.abspath(__file__))
root = os.getcwd()  # director-studio
os.chdir(here)
sys.path.insert(0, here)
saved_argv = sys.argv
sys.argv = [saved_argv[0], "--", "--res", "1080p", "--aspect", "9:16"]
runpy.run_path(os.path.join(here, "build_demo_10s.py"), run_name="__main__")
sys.argv = saved_argv

scene = bpy.context.scene
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
try:
    scene.eevee.taa_render_samples = 16
except Exception:
    pass
scene.frame_start = start
scene.frame_end = end
frames_dir = os.path.join(root, out, "frames")
os.makedirs(frames_dir, exist_ok=True)
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(frames_dir, "f_")
bpy.ops.render.render(animation=True)
print(f"diner-toon frames {start}-{end} -> {frames_dir}")
