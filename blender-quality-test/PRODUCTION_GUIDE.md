# 8-Second Quality Test Preview — Local Render Guide

## Quick Start (3 Steps)
1. **Unzip** `quality_test_preview_blender.zip`.
2. **Windows:** Double-click `render_preview.bat` for a fast 540x960 check (~30-60s) OR `render_final.bat` for full 1080x1920 studio quality.
   **macOS / Linux:** Run `chmod +x render.sh && ./render.sh --preview` (or `--final`).
3. **Inspect:** Play `quality_test_preview.mp4` (auto-muxed if FFmpeg is installed; otherwise import `render_preview/frame_0001.png` into CapCut) OR open `quality_test_preview.blend` directly in Blender to inspect the 4 sets (`X = 0m, 120m, 240m, 360m`).

> **Tip:** To generate only the `.blend` file without rendering frames:
> `python render_local.py --build-only`

## Shot Breakdown (240 Frames @ 30 fps)
- **Shot 1 (F1–F60, 0.0–2.0s):** Dark night bedroom, stylized Hero (spiky hair, dark zip hoodie with electric-blue double stripes) reacting to a glowing smartphone lighting up his face (`45mm` handheld push-in).
- **Shot 2 (F61–F120, 2.0–4.0s):** 3D stylized globe in starry space, cyan Fresnel atmosphere, animated coral-red geodesic laser arc, pulsing radar target rings, `35 KM/H` 3D readout & `TARGET LOCKED` HUD pill (`50mm` orbital sweep).
- **Shot 3 (F121–F180, 4.0–6.0s):** Pitch-black studio, translucent glowing Amber Fresnel X-Ray tube housing revealing an opaque steel notched spinning disc slowing into bullet-time + `1,000 SPINS/SEC` cyan HUD pill (`50mm` studio orbit).
- **Shot 4 (F181–F240, 6.0–8.0s):** Red-alarm concrete containment corridor, strobing crimson beacons, containment wall exploding into 24 tumbling concrete chunks at Frame 200, expanding dust, gaunt glowing-eyed Monster lunging through the breach with jaw snapping open + heavy `28mm` impact shake.

## Optional CapCut SFX Test Cues
- `0.0s`: Soft room tone + subtle synth bass pulse
- `1.2s`: Smartphone vibration buzz + notification chime
- `2.0s`: Digital radar sweep whoosh + sonar ping (`3.0s`)
- `4.0s`: High-speed turbine whirr ramping down into deep slow-mo pitch drop (`4.8s`)
- `6.0s`: Facility klaxon alarm pulse
- `6.65s` (Frame 200): Heavy concrete explosion + debris rattle + distorted screech
