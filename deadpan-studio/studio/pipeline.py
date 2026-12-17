"""The commands: demo, new, preview, approve, acting, final, check."""
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

import bpy

from . import audio, checks, core, director, script_io
from . import config as C

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects"
DRY = bool(os.environ.get("DEADPAN_DRY_RUN"))      # build everything, render nothing

USAGE = """
Deadpan Studio

  demo [--stills]                    10-second quality test (do this first)
  new NAME script.txt voice.wav      check a timed script + voiceover and make a project
  preview NAME                       stills of every shot + a scene.blend you can open and pose
  approve NAME visual                you have looked at the stills and the rig
  acting NAME [--use-blend]          small preview video with sound
  approve NAME acting                you have watched it
  final NAME [--use-blend]           the finished 1080x1920 video
  check NAME                         layout check only (no rendering)

--use-blend renders your hand-edited projects/NAME/scene.blend instead of rebuilding it.
"""


def fail(*messages):
    print()
    for m in messages:
        print("  x " + m)
    print()
    sys.exit(1)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ------------------------------------------------------------------ files and gates
def load(name):
    folder = PROJECTS / name
    if not (folder / "shotlist.json").exists():
        fail(f"there is no project called '{name}'.", f"Make one with:  new {name} script.txt voice.wav")
    return folder, json.loads((folder / "shotlist.json").read_text(encoding="utf-8"))


def fingerprint(folder, shotlist, use_blend=False):
    """Changes whenever the shot list, voice, backdrop, studio code or (optionally) the .blend changes."""
    h = hashlib.sha256()
    files = [folder / "shotlist.json"] + sorted((ROOT / "studio").glob("*.py")) + sorted((ROOT / "monsters").glob("*.json"))
    files += [folder / shotlist["meta"][k] for k in ("audio", "plate") if shotlist["meta"].get(k)]
    if use_blend:
        files.append(folder / "scene.blend")
    for f in files:
        h.update(f.read_bytes())
    return h.hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")


def describe(shotlist):
    for i, s in enumerate(shotlist["shots"], 1):
        acts = ", ".join(f"{b['who']}:{b['do']}" for b in s.get("beats", [])[:5])
        print(f"  shot {i:2d}  {s['start']:6.2f} - {s['end']:6.2f}s  {s['camera']:<13} {acts}")


# ------------------------------------------------------------------ rendering
def _size(scene, kind):
    w, h = C.SIZES[kind]
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    scene.eevee.taa_render_samples = C.SAMPLES[kind]


def still(scene, cam, frame, path):
    _size(scene, "still")
    core.set_media(scene, "IMAGE")
    scene.frame_set(frame)
    scene.camera = cam
    scene.render.filepath = str(path)
    if DRY:
        print(f"  (dry run) would render {path.name}")
        return
    bpy.ops.render.render(write_still=True)


def video_settings(scene, kind):
    _size(scene, kind)
    core.set_media(scene, "VIDEO")
    f = scene.render.ffmpeg
    f.format, f.codec, f.constant_rate_factor = "MPEG4", "H264", "HIGH"
    f.audio_codec, f.audio_bitrate = "AAC", 192


def video(scene, path, kind):
    video_settings(scene, kind)
    scene.render.filepath = str(path)
    w, h = C.SIZES[kind]
    print(f"  rendering {path.name}: {w}x{h}, {scene.frame_end} frames")
    if DRY:
        print("  (dry run) nothing rendered")
        return
    scene.frame_set(scene.frame_start)
    bpy.ops.render.render(animation=True)
    if not path.exists():
        found = sorted(path.parent.glob(path.stem + "*.mp4"), key=os.path.getmtime)
        if found:
            found[-1].replace(path)
    print(f"  saved {path}")


# ------------------------------------------------------------------ commands
def cmd_new(name, script, voice):
    if not re.fullmatch(r"[\w-]+", name):
        fail("use only letters, numbers, - and _ in the project name")
    script, voice = Path(script), Path(voice)
    if not script.exists():
        fail(f"script file not found: {script}")
    if not voice.exists():
        fail(f"voiceover not found: {voice}", "A full video needs BOTH a timed script and its voiceover.")
    meta, lines, errors = script_io.parse(script)
    try:
        seconds = audio.duration(voice)
    except Exception as e:
        fail(f"cannot read the voiceover: {e}")
    errors += script_io.validate(meta, lines, seconds)
    plate = None
    if meta.get("plate"):
        plate = script.parent / meta["plate"]
        if not plate.exists():
            errors.append(f"backdrop image not found: {plate}")
    if errors:
        fail(*errors)
    folder = PROJECTS / name
    if (folder / "shotlist.json").exists():
        fail(f"project '{name}' already exists. Pick another name or delete projects/{name}")
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(script, folder / "script.txt")
    shutil.copy(voice, folder / ("voice" + voice.suffix.lower()))
    if plate:
        shutil.copy(plate, folder / ("plate" + plate.suffix.lower()))
    duration = round(max(seconds, lines[-1]["end"] + 0.4), 3)
    monster = next((L["who"] for L in lines if L["who"] in script_io.monsters()), meta.get("monster", "vendor")).lower()
    shotlist = {"meta": {"title": meta.get("title", name), "set": meta.get("set", "street").lower(),
                         "monster": monster, "fps": C.FPS, "duration": duration,
                         "audio": "voice" + voice.suffix.lower(),
                         "plate": ("plate" + plate.suffix.lower()) if plate else None, "seed": 7},
                "lines": lines, "shots": script_io.direct(meta, lines, duration)}
    write_json(folder / "shotlist.json", shotlist)
    print(f"\n  Project '{name}' is ready: {len(lines)} lines, {duration:.1f} s, {len(shotlist['shots'])} shots.\n")
    describe(shotlist)
    print(f"\n  Next:  preview {name}\n")


def cmd_preview(name):
    folder, shotlist = load(name)
    try:
        ctx = director.build(shotlist, folder)
    except ValueError as e:
        fail(*str(e).split("\n"))
    problems = checks.run(ctx)
    print("\n  Layout check: " + ("all faces framed and clear." if not problems else f"{len(problems)} thing(s) to fix:"))
    for p in problems:
        print("   - " + p)
    manifest = read_json(folder / "preview.json")
    blend = folder / "scene.blend"
    if blend.exists() and manifest.get("blend") and sha(blend) != manifest["blend"]:
        blend = folder / "scene_rebuilt.blend"
        print("  Your edited scene.blend is untouched. A fresh copy was saved as scene_rebuilt.blend")
    video_settings(ctx["scene"], "final")                   # so Render Animation in Blender gives a 1080x1920 video with sound
    ctx["scene"].render.filepath = f"//{name}_from_blender.mp4"
    bpy.context.preferences.filepaths.save_version = 0      # no .blend1 clutter
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    out = folder / "preview"
    out.mkdir(exist_ok=True)
    cards = []
    for i, (shot, (cam, first, last)) in enumerate(zip(ctx["shots"], ctx["cams"]), 1):
        frames = [first + int((last - first) * 0.65)]
        extra = [b for b in shot.get("beats", []) if b["do"] in ("paddle", "headlamp_on")]
        if extra:
            frames.append(min(last, ctx["scene"].frame_end, first + int(extra[-1].get("t", 0) * ctx["fps"]) + 12))
        for j, frame in enumerate(dict.fromkeys(frames)):
            png = out / f"shot{i:02d}{'b' if j else ''}.png"
            still(ctx["scene"], cam, frame, png)
            cards.append((png.name, f"shot {i}  {shot['start']:.1f}-{shot['end']:.1f}s  {shot['camera']}"))
    figures = "".join(f"<figure><img src='preview/{p}' width='270'><figcaption>{c}</figcaption></figure>" for p, c in cards)
    (folder / "preview.html").write_text(
        "<meta charset='utf-8'><title>Preview</title><body style='background:#111;color:#ddd;font:14px sans-serif'>"
        "<style>figure{display:inline-block;margin:8px;vertical-align:top}</style>"
        f"<h2>{shotlist['meta'].get('title', name)}</h2>"
        "<p>Check: faces readable on a phone, captions not covering a face, outline visible, light looks motivated.</p>"
        + figures, encoding="utf-8")
    write_json(folder / "preview.json", {"fingerprint": fingerprint(folder, shotlist),
                                         "blend": sha(blend) if blend.name == "scene.blend" else manifest.get("blend")})
    print(f"\n  Open  projects/{name}/preview.html  and look at every shot.")
    print(f"  Open  projects/{name}/{blend.name}  in Blender to check and pose the rig (CTRL_ objects).")
    print(f"  Happy? Run:  approve {name} visual\n")
    return ctx


def cmd_approve(name, gate):
    if gate not in ("visual", "acting"):
        fail("approve what? Use:  approve NAME visual   or   approve NAME acting")
    folder, shotlist = load(name)
    manifest = read_json(folder / ("preview.json" if gate == "visual" else "acting.json"))
    if not manifest:
        fail(f"run '{'preview' if gate == 'visual' else 'acting'} {name}' first, and look at the result")
    if manifest["fingerprint"] != fingerprint(folder, shotlist, manifest.get("use_blend", False)):
        fail("something changed after that preview was made. Run it again, then approve.")
    approvals = read_json(folder / "approvals.json")
    approvals[gate] = manifest["fingerprint"]
    write_json(folder / "approvals.json", approvals)
    print(f"\n  {gate} approved.\n")


def _scene(folder, shotlist, use_blend):
    if use_blend:
        blend = folder / "scene.blend"
        if not blend.exists():
            fail("there is no scene.blend yet. Run preview first.")
        bpy.ops.wm.open_mainfile(filepath=str(blend))
        return bpy.context.scene
    try:
        return director.build(shotlist, folder)["scene"]
    except ValueError as e:
        fail(*str(e).split("\n"))


def cmd_acting(name, use_blend):
    folder, shotlist = load(name)
    if read_json(folder / "approvals.json").get("visual") != fingerprint(folder, shotlist):
        fail("approve the visual preview first:  preview, look, then  approve " + name + " visual")
    video(_scene(folder, shotlist, use_blend), folder / "acting.mp4", "acting")
    write_json(folder / "acting.json", {"fingerprint": fingerprint(folder, shotlist, use_blend), "use_blend": use_blend})
    print(f"\n  Watch projects/{name}/acting.mp4, then:  approve {name} acting\n")


def cmd_final(name, use_blend):
    folder, shotlist = load(name)
    approvals = read_json(folder / "approvals.json")
    if approvals.get("visual") != fingerprint(folder, shotlist):
        fail("the visual preview is not approved (or something changed since).", f"Run  preview {name}  then  approve {name} visual")
    if approvals.get("acting") != fingerprint(folder, shotlist, use_blend):
        fail("the acting preview is not approved (or something changed since).",
             f"Run  acting {name}{' --use-blend' if use_blend else ''}  then  approve {name} acting")
    video(_scene(folder, shotlist, use_blend), folder / "final.mp4", "final")


def cmd_check(name):
    folder, shotlist = load(name)
    try:
        ctx = director.build(shotlist, folder)
    except ValueError as e:
        fail(*str(e).split("\n"))
    problems = checks.run(ctx)
    print("\n  " + ("Layout is clean." if not problems else f"{len(problems)} thing(s) to fix:"))
    for p in problems:
        print("   - " + p)
    print()


def cmd_demo(stills_only):
    folder = PROJECTS / "demo"
    folder.mkdir(parents=True, exist_ok=True)
    shotlist = json.loads((ROOT / "demo" / "shotlist.json").read_text(encoding="utf-8"))
    sfx = []
    for s in shotlist["shots"]:
        for b in s["beats"]:
            if b["do"] in ("headlamp_on", "paddle"):
                sfx.append((s["start"] + b["t"], "click" if b["do"] == "headlamp_on" else "ding"))
    audio.synth(folder / "voice.wav", shotlist["lines"], shotlist["meta"]["duration"], sfx)
    write_json(folder / "shotlist.json", shotlist)
    ctx = cmd_preview("demo")
    if not stills_only:
        video(ctx["scene"], folder / "demo_10s.mp4", "demo")
        print("\n  Quality test finished. Watch projects/demo/demo_10s.mp4 and look at projects/demo/preview.html\n")


def main(argv):
    if not argv:
        print(USAGE)
        return
    if bpy.app.version < (4, 2, 0):
        fail(f"This needs Blender 4.2 or newer (4.5 LTS recommended). You have {bpy.app.version_string}.")
    cmd, args = argv[0], argv[1:]
    flags = {a for a in args if a.startswith("--")}
    args = [a for a in args if not a.startswith("--")]
    try:
        if cmd == "demo":
            cmd_demo("--stills" in flags)
        elif cmd == "new" and len(args) == 3:
            cmd_new(*args)
        elif cmd == "preview" and len(args) == 1:
            cmd_preview(args[0])
        elif cmd == "approve" and len(args) == 2:
            cmd_approve(*args)
        elif cmd == "acting" and len(args) == 1:
            cmd_acting(args[0], "--use-blend" in flags)
        elif cmd == "final" and len(args) == 1:
            cmd_final(args[0], "--use-blend" in flags)
        elif cmd == "check" and len(args) == 1:
            cmd_check(args[0])
        else:
            print(USAGE)
            sys.exit(1)
    except (ValueError, FileNotFoundError, RuntimeError) as e:
        fail(*str(e).split("\n"))
