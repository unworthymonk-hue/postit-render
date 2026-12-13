# InkCraft 2D Cinema Studio — Mode A 10-Second Demo (*The Midnight Diner*)

A 100% pure 2D Vector SVG + 2.5D Multi-Plane Parallax Remotion project built directly from the **InkCraft 2D Cinema Studio** pipeline (zero Three.js/WebGL dependencies, 100% deterministic frame math).

## Included Compositions

- **`Demo10s`** (`1080x1920`, 30fps, 300 frames) — 9:16 Vertical Shorts Studio Master (*The Midnight Diner*)
- **`Demo10sWidescreen`** (`1920x1080`, 30fps, 300 frames) — 16:9 Widescreen version
- **`AssetPreviewBoard`** (`1920x1080`, 30fps, 180 frames) — 4-angle turnarounds + 5-expression strips for **Kai** and **The Tall Man**, plus character-free 2D architectural set stills

## Local Preview & Studio Render Commands

```bash
# 1. Unzip, install dependencies, and open Remotion Studio preview
npm install
npm run dev

# 2. Render 10-Second Demo locally (1080p Studio Master)
npx remotion render Demo10s out/demo_1080p.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --audio-bitrate=320k

# 3. Render 10-Second Demo locally (Native 4K Broadcast Master)
npx remotion render Demo10s out/demo_4k.mp4 --scale=2 --codec=h264 --crf=15 --pixel-format=yuv420p --audio-bitrate=320k

# 4. Render 16:9 Widescreen Demo locally
npx remotion render Demo10sWidescreen out/demo_widescreen_1080p.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --audio-bitrate=320k
```

## Audio & SFX Cues

Frame-accurate SFX cue timestamps (30fps) are exported in `public/sfx_cues.json`:
- `f0` (`0.00s`): `night_rain_street_bed`
- `f89` (`2.97s`): `fast_whip_wipe_whoosh`
- `f96` (`3.20s`): `diner_rain_on_glass_bed`
- `f148` (`4.93s`): `heavy_table_slam_impact`
- `f268` (`8.93s`): `cinema_sub_bass_boom`
