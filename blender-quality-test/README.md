# Quality Test Preview — 8-second Blender Short (Blender 4.2 – 5.3+)

Four 2-second shots rendered 9:16 @ 30 fps: night room hero → 3D globe laser arc → amber X-ray cutaway → red-alarm corridor shatter.

## Run
1. Install Blender 4.2+ (add to PATH, or pass `--blender "/path/to/blender"`), plus optional FFmpeg for MP4 muxing.
2. Windows: double-click `render_preview.bat` (540x960, 16 samples) or `render_final.bat` (1080x1920, 48 samples).
   macOS/Linux: `./render.sh --preview` or `./render.sh --final`.
3. Output: `output_preview.mp4` / `output_final.mp4` (PNG sequence in `render_preview/` or `render_final/` if FFmpeg is missing).
4. `python render_local.py --build-only` saves `project.blend` to inspect in the GUI. Add `--burn-captions` for 3D captions; `captions.srt` is always written for CapCut.

## Tuning
Light energies: top of `materials_and_lighting.py`. Character proportions: `HERO_SPEC` / `MONSTER_SPEC` in `characters_and_rigs.py`.
Custom models: put `hero.glb` / `monster.glb` in `assets/characters/`.
