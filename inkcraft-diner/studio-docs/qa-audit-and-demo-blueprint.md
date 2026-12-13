# 14-Point Studio QA Audit & Mode A Demo Blueprint (*The Midnight Diner*)

Run EVERY item below before packaging any demo or full video ZIP. Fix any failure before delivery.

## 14-Point Studio QA Audit

1. **Pure 2D Vector + 2.5D Parallax Compliance:** Zero Three.js / WebGL dependencies; all assets render in crisp SVG + CSS 2.5D parallax for native 1080p and 4K (`--scale=2`) clarity.
2. **Signature InkCraft 2D Character Proportions:** Confirmed sculpted squircle-jaw heads (no plain circles/eggs), accurate archetype head-to-body ratios, tapered torsos, and articulated 5-finger hands with locked prop sockets.
3. **Variable Chromatic Ink Hierarchy:** Outer contours use `#14111A` (`3.2px`), internal folds use `#231E2E` (`1.8px`), facial skin-ink uses darkened skin tone (`1.5px`) — zero harsh uniform `#000000` everywhere.
4. **3-Tone Cel + Rim-Light Shading:** Every character head, torso, and limb renders base gradient + directional shadow crescent + key-synced `2.4px` rim-light highlight.
5. **Multi-Angle & Expressive Face Rig:** Characters use the appropriate view (`front`, `three_quarter`, `profile`, `back`), non-touching glossy eyes with dual catchlights, opaque eyelid masks (`deadpan`, `skeptical`, `angry_v`, `shocked`, `smug`), and smooth 6–8 frame viseme lip-sync.
6. **Zero Frozen Mannequins:** Every visible character runs continuous breathing, unique staggered `blinkOffsetFrames`, eye-lead pupil glances (`lookX`/`lookY` firing 4–6 frames before reactions), and active posture/hand motion.
7. **5-Plane Parallax World Depth:** Every scene separates `Plane 0` (sky) -> `Plane 1` (architectural shell) -> `Plane 2` (set & props) -> `Plane 3` (characters + contact shadows) -> `Plane 4` (edge-only blurred foreground).
8. **Mandatory 12–20 Environmental Details:** Every room/street includes architectural trim (baseboards, molding, window glints), procedural SVG textures (wood/tile/brick/asphalt), clustered micro-props, and grounded contact shadows.
9. **2D Cinema Lighting Stack:** Confirmed `multiply` darkness veil + `screen` volumetric light cones + elliptical floor/table pools + synced character rim-lights (zero flat unlit white walls).
10. **Scene-Motivated Camera & Safe Corridor:** Every shot uses `Cinema2DCameraRig` with continuous living motion through the final frame; foreground framing props stay in outer 12% and NEVER block faces.
11. **Fast Wipes Only (6–8 Frames):** Any foreground pass wipe (`FastForegroundWipe2D`) sweeps cleanly across frame in `6–8 frames` max.
12. **Clean Cinema Framing & Opaque Chapter Card:** Zero ugly grey subtitle boxes; if captions are explicitly requested, use crisp outlined cinema subtitles with keyword color accents (`#FF4D4D` / `#FFD166`) in bottom-safe zone; chapter breaks use `OpaqueLuxuryChapterCard` in a non-overlapping `<Series.Sequence>`.
13. **100% Deterministic Animation:** Zero `Math.random()`, zero CSS `@keyframes`, zero `Date.now()`; every frame derives purely from `useCurrentFrame()`.
14. **Zero-Render ZIP Delivery:** Confirmed ZERO render commands executed inside AI; complete runnable project + `public/sfx_cues.json` + exact local 1080p/4K render commands packaged into one downloadable ZIP.

---

## Mode A: Exact 10-Second Demo Blueprint (*The Midnight Diner*, 300 Frames @ 30fps)

Supports both `1080x1920` (9:16 Shorts default) and `1920x1080` (16:9 widescreen) via responsive `viewBox`.

### Cast Definitions
- **Kai (Hero Youth):** `archetype="youth"`, `skinColor="#D9A88A"`, `hairColor="#1E1B24"`, `jacketColor="#23314A"` (deep navy utility hoodie with `#E8B84B` gold beanie stripe & cream drawstrings), `pantsColor="#1A1F2B"`, `eyeColor="#2B211B"`.
- **The Tall Man (Villain):** `archetype="brute"`, `skinColor="#B8C2C8"`, `hairColor="#16181F"`, `jacketColor="#243026"` (dark olive heavy trenchcoat with shearling collar `#B8A68C`), `pantsColor="#1C1917"`, `eyeColor="#E6B84C"` (eerie amber eyes).

### Shot-by-Shot Schedule (300 Frames Total)

| Shot | Frames (Time) | Set & Mood | Camera Move | Character Blocking & Performance | Transition |
| --- | --- | --- | --- | --- | --- |
| **Shot 1** | `f0–96` (`0.0–3.2s`) | `RainyNightStreet2D` (`rainy_street_noir`) | `tracking_follow` (pan left `x: +40 -> -35`, zoom `1.0 -> 1.06`) | Kai (`three_quarter`, `walk_and_hold` with coffee cup) walks across wet sidewalk under amber streetlamp; Tall Man stands in deep background-right (`profile`, `idle_alive`) watching under distant neon diner sign. Angled rain + puddle splashes. | 7f `FastForegroundWipe2D` (`f89–96`) |
| **Shot 2** | `f96–204` (`3.2–6.8s`) | `MidnightDinerInterior2D` (`warm_diner_night`) | `dialogue_drift` (`zoom: 1.0 -> 1.09`, `impactFrames={[52]}` at table slam `f148`) | Staggered booth confrontation: Tall Man midground-right (`lean_forward`, `angry_v`, `isTalking` 7f lip-sync, slams table at local `f52`); Kai foreground-left (`sit_relaxed`, `deadpan`, calmly lifts coffee cup & sips at `f20–65`). Overhead red pendant light cone + table pool + rain outside window. | Hard cut on beat |
| **Shot 3** | `f204–268` (`6.8–8.93s`) | `MidnightDinerInterior2D` (Tight Crop, `warm_diner_night`) | `slow_push_in` (`zoom: 1.48 -> 1.64`, centered on Kai) | Kai (`three_quarter`, `talk_gesturing`): eye-lead glance (`lookX: -0.2 -> +0.65` at `f6`), single-brow `skeptical` lift at `f12`, calm deadpan lip-sync (`f16–52`), faint coffee steam curling in blurred foreground. | Hard cut to card |
| **Shot 4** | `f268–300` (`8.93–10.0s`) | Opaque Title Card | Static 2D | `OpaqueLuxuryChapterCard` (`EPISODE I` / `THE MIDNIGHT DINER`) | End |
