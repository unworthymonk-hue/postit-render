# 2.5D Multi-Plane Parallax Camera Direction

Direct every 2D camera move like a live-action cinematographer. **Never freeze the frame or pick random zoom curves.** Every pan, push-in, tilt, whip-pan, and impact shake MUST be motivated by character action and emotional beats.

Import and wrap every scene in `modules/2d-camera/Cinema2DCameraRig.tsx`.

## Scene-Motivated 2.5D Camera Matrix

| Scene Purpose | Camera Preset | Pan / Zoom Formula | Motion Feel |
| --- | --- | --- | --- |
| **Establishing Location / World Scale** | `establishing_pan` | Smooth horizontal slide (`±70px`) across 5 parallax planes at `1.04x` | Steady ease-out |
| **Walking / Journeying** | `tracking_follow` | Parallel horizontal tracking matching character velocity with 30% lead room | Locked + soft settle |
| **Dialogue / Confrontation** | `dialogue_drift` | Subtle push-in (`1.00 -> 1.09`) + micro handheld breath (`±2.5px`) | Continuous living lens |
| **Deadpan Punchline / Reaction** | `slow_push_in` | Tight crop (`1.45 -> 1.62`) centered directly on character's eyes | Smooth tension pull |
| **Threat / Uncanny Tilt** | `dutch_tension` | Subtle roll (`0deg -> 3.5deg`) + slow zoom | Uneasy psychological tilt |
| **Height / Ceiling-to-Floor Reveal** | `crane_tilt` | Vertical pan (`-90px -> +60px`) across multi-plane room/street | S-curve ease-in-out |
| **Table Slam / Scare / Impact** | `impactFrames={[f]}` | Exponentially damped XY camera shake (`14px` decaying over `9 frames`) | Crisp physical punch |

## Critical 2D Cinematography Laws

1. **Multi-Plane Parallax Multipliers:** Wrap layers in `<ParallaxPlane2D depth={0.15 | 0.55 | 0.85 | 1.0 | 1.35}>`. As the camera pans or pushes in, far skies move slowly (`0.15x`), architecture moves at `0.55x`, hero characters at `1.0x`, and outer foreground framing at `1.35x`—creating genuine cinema depth in pure 2D!
2. **Fast Foreground Wipes Only (`6–8 frames`):** Use `FastForegroundWipe2D` to whip a dark pillar, doorway, or lamppost cleanly across the lens in `6–8 frames` (`0.20–0.26s`). Never stall a black rectangle over the screen for 1 second.
3. **Hero Safe Corridor:** Keep foreground edge framing (`depth={1.35}`) strictly in the outer 12% of frame and apply `blurPx={2.5}` so it enhances depth without ever blocking faces or subtitles.
