# ToonCraft 3D-EEVEE Studio — 10-Second Demo (*The Midnight Diner 3D-Toon*)

Complete, reference-free Blender (`bpy`) + EEVEE 3D-Toon project compatible with **Blender 3.6 through 4.5+** (`BLENDER_EEVEE` and `BLENDER_EEVEE_NEXT`).

## Included Files
- `build_demo_10s.py` — Builds all 4 shots (300 frames @ 30fps) in one `.blend` scene (`out/midnight_diner_demo.blend`) and optionally renders MP4.
- `preview_assets.py` — Renders character-free lit 3D world stills, 4-angle character turnarounds, and close-up face/eye sheets into `out/previews/`.
- `studio/` — Verified `eevee_lighting_rig.py`, `toon_character_rig.py`, `toon_world_kit.py`, and `cinema_camera_rig.py`.
- `public/sfx_cues.json` — Frame-locked SFX cue manifest synced to the table slam (`f148`) and chapter card (`f269`).
- `render_local.sh` / `render_local.bat` — One-command local render helpers.

## Local Blender Commands

```bash
# 1. Inspect interactively in Blender UI
blender --python build_demo_10s.py

# 2. Render 10-Second Demo locally (1080p Studio Master, 9:16 Shorts)
blender --background --python build_demo_10s.py -- --render --res 1080p --aspect 9:16

# 3. Render 10-Second Demo locally (1080p Widescreen 16:9)
blender --background --python build_demo_10s.py -- --render --res 1080p --aspect 16:9

# 4. Render Native 4K Broadcast Master locally
blender --background --python build_demo_10s.py -- --render --res 4k --aspect 9:16

# 5. Optional: Render character turnaround & lit world preview stills
blender --background --python preview_assets.py -- --res 1080p
```
