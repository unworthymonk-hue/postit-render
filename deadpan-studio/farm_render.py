"""Farm chunk renderer: build underbed scene, render frame range as PNGs.
Usage: blender -b --factory-startup -P farm_render.py -- --frames S E --out OUT
Preview override: 540x960, 4 samples. Voice is placeholder blips, synthesized
on-farm from shotlist lines (same as demo); parent muxes supplied voice.wav."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import bpy  # noqa: E402
from studio import audio, core, director  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
fstart, fend = int(argv[argv.index("--frames") + 1]), int(argv[argv.index("--frames") + 2])
out = Path(argv[argv.index("--out") + 1])
if not out.is_absolute():
    out = Path.cwd() / out
frames_dir = out / "frames"
frames_dir.mkdir(parents=True, exist_ok=True)

folder = ROOT / "projects" / "underbed"
folder.mkdir(parents=True, exist_ok=True)
shotlist = json.loads((folder / "shotlist.json").read_text(encoding="utf-8"))
sfx = []
for s in shotlist["shots"]:
    for b in s["beats"]:
        if b["do"] in ("headlamp_on", "paddle"):
            sfx.append((s["start"] + b["t"], "click" if b["do"] == "headlamp_on" else "ding"))
audio.synth(folder / "voice.wav", shotlist["lines"], shotlist["meta"]["duration"], sfx)

ctx = director.build(shotlist, folder)
scene = ctx["scene"]
scene.render.resolution_x, scene.render.resolution_y = 540, 960
scene.render.resolution_percentage = 100
try:
    scene.eevee.taa_render_samples = 4
except Exception as e:
    print("samples override skipped:", e)
core.set_media(scene, "IMAGE")
scene.frame_start, scene.frame_end = fstart, fend
scene.render.filepath = str(frames_dir / "f_")
scene.render.image_settings.file_format = "PNG"
bpy.ops.render.render(animation=True)
print(f"deadpan underbed frames {fstart}-{fend}: {len(list(frames_dir.glob('f_*.png')))}")
