# 2D Cinema Lighting & Blend-Mode Compositing

Lighting is what transforms flat vector illustrations into atmospheric animated cinema. **Never leave a 2D night or interior scene unlit and flat.** Always apply the 3-layer 2D compositing rig in `modules/2d-lighting/Lighting2DRig.tsx`:

1. **Multiply Darkness Veil (`mixBlendMode: 'multiply'`):** Wraps characters and world in unified shadow depth (`0.50–0.72` opacity for night/noir/thriller; `0.20–0.35` for bright kitchens/classrooms).
2. **Screen Volumetric Light Cones (`mixBlendMode: 'screen'`):** Soft angled SVG gradient cones radiating from pendant lamps, streetlamps, headlights, windows, or glowing computer monitors.
3. **Elliptical Floor & Tabletop Light Pools:** Warm or cyan radial pools projected directly onto surfaces beneath every practical fixture—with deterministic subtle flicker (`useCurrentFrame()`) for neon signs, fluorescent tubes, and fires.

## Syncing Character Rim-Lights

Always match each character's `rimLightColor` and `lightDirection` props in `InkCraft2DCharacterRig` to the nearest practical light in `Lighting2DRig`:
- Under amber pendant/streetlamp -> `rimLightColor="#FFD79A"`, `lightDirection="top"`
- Facing computer/TV monitor -> `rimLightColor="#8CF0FF"`, `lightDirection="right"`
- Red alarm/horror glow -> `rimLightColor="#FF8A8A"`, `lightDirection="left"`
