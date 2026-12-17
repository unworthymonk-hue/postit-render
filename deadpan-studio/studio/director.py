"""Builds the whole scene from a shot list."""
import random
from pathlib import Path

import bpy

from . import audio, camera, core, roster, sets
from . import config as C
from .hero import Hero
from .monsters import make as make_monster


def validate(shotlist):
    meta, shots, errors = shotlist["meta"], shotlist["shots"], []
    if not shots:
        errors.append("the shot list has no shots")
    previous = 0.0
    for i, s in enumerate(shots, 1):
        if s.get("camera") not in camera.PRESETS:
            errors.append(f"shot {i}: camera '{s.get('camera')}' is not one of {', '.join(camera.PRESETS)}")
        if abs(s["start"] - previous) > 0.02:
            errors.append(f"shot {i} should start at {previous:.2f} s (it starts at {s['start']:.2f}); no gaps or overlaps")
        if s["end"] < s["start"] + 0.2:
            errors.append(f"shot {i}: must last at least 0.2 s")
        for b in s.get("beats", []):
            if b.get("who") not in ("hero", "monster", "camera") or "do" not in b:
                errors.append(f"shot {i}: every beat needs  who (hero/monster/camera)  and  do")
        previous = s["end"]
    if shots and abs(previous - float(meta["duration"])) > 0.05:
        errors.append(f"the last shot ends at {previous:.2f} s but the video lasts {meta['duration']} s")
    if meta.get("monster", "vendor").lower() not in roster.monster_names():
        errors.append(f"unknown monster '{meta.get('monster')}' (use {', '.join(roster.monster_names())})")
    return errors


def build(shotlist, project_dir):
    errors = validate(shotlist)
    if errors:
        raise ValueError("\n".join(errors))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    core.reset()
    scene = bpy.context.scene
    core.set_engine(scene)
    meta, lines, shots = shotlist["meta"], shotlist["lines"], shotlist["shots"]
    fps, total = int(meta.get("fps", C.FPS)), float(meta["duration"])
    scene.render.fps, scene.render.fps_base = fps, 1.0
    scene.view_settings.view_transform = "Standard"
    scene.frame_start, scene.frame_end = 1, int(round(total * fps))
    scene.render.resolution_x, scene.render.resolution_y = C.SIZES["still"]
    rng = random.Random(meta.get("seed", 7))
    tl = core.Timeline(fps)
    sets.build(meta, project_dir, scene.frame_end, rng)
    hero = Hero(tl)
    monster = make_monster(meta.get("monster", "vendor"), tl)
    hero.aim_lamp_at(monster.face_empty)
    paddle_at = min((s["start"] + b.get("t", 0) for s in shots for b in s.get("beats", [])
                     if b["who"] == "hero" and b["do"] == "paddle"), default=None)
    cams = []
    for i, shot in enumerate(shots):
        first = tl.frame(shot["start"])
        last = max(first, min(scene.frame_end, tl.frame(shot["end"]) - 1))
        shake = [tl.frame(shot["start"] + b.get("t", 0)) for b in shot.get("beats", []) if b["who"] == "camera"]
        cam, pos = camera.make(i, shot, hero, monster, first, last, shake, rng, paddle_at is not None and shot["end"] > paddle_at)
        scene.timeline_markers.new(cam.name, frame=first).camera = cam
        cams.append((cam, first, last))
        ctx = {"cam": pos, "monster": monster.face_rest(), "hero": hero.face_rest()}
        for b in sorted(shot.get("beats", []), key=lambda b: b.get("t", 0)):
            if b["who"] != "camera":
                actor = hero if b["who"] == "hero" else monster
                actor.do(b["do"], shot["start"] + b.get("t", 0), ctx, b.get("value"))
    for shot in shots:
        if shot["camera"] in ("monster_close", "monster_low"):    # a half-cropped Wren would look like a mistake
            tl.key(hero.stage, "location", -0.9, shot["start"], 0, 0)
            tl.key(hero.stage, "location", 0.0, shot["end"], 0, 0)
    audio_path = Path(project_dir) / meta["audio"] if meta.get("audio") else None
    env = audio.envelope(audio_path, fps) if audio_path and audio_path.exists() else None
    for line in lines:
        actor = hero if line["who"] == "WREN" else monster if line["who"] == monster.kind else None
        if actor:
            actor.talk(audio.mouth_samples(line, env, fps), line["end"])
    hero.idle(total, rng)
    monster.idle(total, rng)
    camera.captions(tl, lines, shots, [c[0] for c in cams], total)
    _line_weights(cams, shots, hero, monster, paddle_at)
    tl.bake()
    if env is not None:
        core.add_sound(scene, audio_path.resolve())
    scene.camera = cams[0][0]
    scene.frame_set(1)
    return dict(scene=scene, hero=hero, monster=monster, shots=shots, cams=cams, total=total, fps=fps,
                audio=audio_path if env is not None else None)


def _line_weights(cams, shots, hero, monster, paddle_at):
    """Outlines are world-space shells, so key their thickness per shot to keep the same pixel weight."""
    mods = [(ob, ob.modifiers["outline"]) for ob in bpy.data.objects if "outline" in ob.modifiers]
    base = [m.thickness for _, m in mods]
    for shot, (cam, first, last) in zip(shots, cams):
        target, pos, lens = camera.frame_shot(shot["camera"], hero, monster, paddle_at is not None and shot["end"] > paddle_at)
        height = (pos - target).length * 32 / lens
        scale = min(max(height * C.OUTLINE_PX / 1280 / C.OUTLINE, 0.3), 2.2)
        for (ob, mod), t in zip(mods, base):
            mod.thickness = t * scale
            for frame in {first, last}:                 # same value at both ends = a hold, then a clean step
                mod.keyframe_insert("thickness", frame=frame)
