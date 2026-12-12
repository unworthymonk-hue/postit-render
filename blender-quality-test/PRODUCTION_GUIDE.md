# Quality Test Preview v2 — Local Blender Render Guide

## Step 1: Check Real Blender Reference Stills First (~10 Seconds!)
Double-click `render_ref_sheets.bat` (or run `./render.sh --ref-sheets`).
This renders **6 actual Blender PNG stills** into `reference_sheets/`:
- `01_ref_hero_turnaround.png` (3-angle Blender studio sheet of the sculpted Hero)
- `02_ref_monster_turnaround.png` (3-angle Blender studio sheet of the sculpted Monster)
- `03_ref_shot1_nightroom.png` (Frame 39)
- `04_ref_shot2_globe.png` (Frame 98)
- `05_ref_shot3_xray.png` (Frame 152)
- `06_ref_shot4_breach.png` (Frame 212)

## Step 2: Render the 8-Second Animation
- **Fast Draft (540x960, 24 spp):** Double-click `render_preview.bat` (or `./render.sh --preview`).
- **Full Studio Final (1080x1920, 64 spp):** Double-click `render_final.bat` (or `./render.sh --final`).

## What Was Fixed From v1
1. **HUD Pills:** Rebuilt with exact 2D stadium math + hollow neon outline curves — zero horizontal bevel spikes, true dark obsidian glass fill.
2. **Shot 1 (Night Room & Hero):** Continuous SUBSURF lofted hoodie + sleeves, 2-bone analytical IK hands gripping real UI smartphone, 26 tapered curved 3D Bezier hair locks (zero cones!), soft controlled 2.2W->4.6W phone glow (zero blown-out white chin!), dressed bedroom + shallow depth of field.
3. **Shot 2 (3D Globe):** Bundled real 2048x1024 stylized Earth albedo/roughness/bump maps (Americas, Greenland, Europe, Africa!) on a seam-free UV sphere, 3 pulsing coral-red radar rings, compact non-shadow-casting `35 KM/H`, full globe cleanly framed inside 9:16.
4. **Shot 3 (Amber X-Ray):** Crystal-clear low-opacity center Fresnel glass shell (`0.025`), detailed spoked 16-tooth machined steel rotor + stepped shaft bearings + muzzle optic, entire device framed diagonally inside 9:16.
5. **Shot 4 (Corridor Breach):** Fixed Monster forward-lunging sprint pose (no more overhead Y-pose!), sculpted SUBSURF emaciated anatomy, 32 sharp jagged concrete shards + 8 bent rusty rebar rods, 9 soft radial-noise billowing smoke cards (zero solid grey bubbles!), wet puddle reflections + overhead industrial conduit pipes.
6. **Captions:** Auto-loaded bold system font + emission strictly below glare threshold (`0.95 < 1.30`) for razor-sharp zero-halo lettering.
