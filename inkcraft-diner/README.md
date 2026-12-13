# InkCraft 2D Cinema Studio v2 — *The Midnight Diner v2* (10-Second Demo)

Pure 2D Vector + SVG Shaders + 2.5D Multi-Plane Parallax Remotion project (zero Three.js/WebGL dependencies).

## Compositions Included
- **`Demo10s`** (`1080x1920`, 30fps, 300 frames / 10.0s):
  - **Shot 1 (`f0–96`):** 1-point perspective rainy alley (`RainyAlleyStreet2D`), world-space `SoftVolumetricBeam2D` & 3-pass `BloomHalo2D`, wet asphalt reflections, Kai walking with coffee cup, Tall Man silhouetted under red lantern, 7-frame `FastForegroundWipe2D`.
  - **Shot 2 (`f96–204`):** `MidnightDinerInterior2D` with corner AO, bokeh rain window, world-space locked pendant lamp beam, seated masking (`hideLegsWhenSeated={true}`), Tall Man table slam at local `f52` (`impactFrames={[52]}`), Kai deadpan coffee sip.
  - **Shot 3 (`f204–268`):** Shallow-DOF tight reaction close-up (`bgBlurPx={3.5}`), focal-locked zoom (`transformOrigin="34% 62%"`), eye-lead glance (`-0.15 -> +0.65`), `skeptical` brow swap, 7-frame lip-sync, foreground `SteamCurls2D`.
  - **Shot 4 (`f268–300`):** Non-overlapping `OpaqueLuxuryChapterCard` (`EPISODE I` / `THE MIDNIGHT DINER`).
- **`AssetPreviewBoard`** (`1920x1080`, 30fps, 180 frames): 4-angle character turnarounds for Kai & The Tall Man, close-up face/eye shader inspection, and character-free perspective sets.

## Local Preview & Render Commands

```bash
# 1. Install dependencies and launch Remotion Studio preview
npm install
npm run dev

# 2. Render 10-Second Demo locally (1080p Studio Master)
npx remotion render Demo10s out/demo_1080p.mp4 --codec=h264 --crf=16 --pixel-format=yuv420p --audio-bitrate=320k

# 3. Render 10-Second Demo locally (Native 4K Broadcast Master)
npx remotion render Demo10s out/demo_4k.mp4 --scale=2 --codec=h264 --crf=15 --pixel-format=yuv420p --audio-bitrate=320k
```
