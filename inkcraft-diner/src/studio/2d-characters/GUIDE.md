# InkCraft 2D Characters — Signature Stylized Rigging Guide

Craft original, instantly recognizable **InkCraft 2D** characters engineered for razor-sharp 1080p and native 4K (`--scale=2`) Remotion rendering inside ultra-detailed 2D worlds.

Import and configure `modules/2d-characters/InkCraft2DCharacterRig.tsx` directly—never simplify its sculpted jaw geometry, chromatic ink hierarchy, 3-tone cel+rim shading, or articulated 5-finger hands.

## What Makes InkCraft 2D Unique & Cinema-Grade

1. **Sculpted Squircle-Jaw Head (Zero Plain Egg/Circle Heads):**
   - Heads combine a slightly domed cranium, gently tapered cheeks, a subtle chin plane, and a minimalist skin-ink nose bridge/shadow dot. This gives far stronger emotional readability and original channel branding than generic circle-head puppets.
2. **Variable Chromatic Ink Hierarchy:**
   - Outer silhouette: `#14111A` at `3.2px`
   - Interior seams, lapels, drawstrings, cuffs: `#231E2E` at `1.8px`
   - Finger splits, laces, hair accents: `#2B2538` at `1.3px`
   - Facial skin-ink (nose, ear curl, chin crease): darkened skin color at `1.5px`
3. **Built-In 3-Tone Cel + Key-Synced Rim-Light Shader:**
   - Every head, torso, and limb automatically receives:
     - Base subtle vertical gradient (never flat plastic)
     - Directional cel-shadow crescent opposite `lightDirection` (`'left' | 'right' | 'top'`)
     - Crisp `2.4px` colored **Rim-Light Highlight** (`rimLightColor`, e.g., `#FFD79A` amber or `#7CCBFF` cyan) hugging the lit edge so characters pop cleanly off richly detailed 2D rooms and dark streets!
4. **High-Clarity Expressive Eyes & Independent Brows:**
   - Spaced almond-oval eyes with thick `4px` tapered upper lash arcs, dual-tone gradient irises, pupils with `lookX`/`lookY` tracking, and **dual specular catchlights** (primary + secondary).
   - 7 Opaque Eyelid States: `neutral`, `deadpan` (signature cool heavy-lid 38% drop), `skeptical` (asymmetric lid + cocked brow), `angry_v` (steep inward V-cut), `shocked` (wide open whites), `tired`, `smug`.
5. **9-Shape Smooth Viseme Lip-Sync:**
   - `closed`, `smirk`, `frown`, `open_ah`, `open_eh`, `round_oh`, `wide_yell`, `teeth_grit`, `sip_o`.
   - When `isTalking={true}`, mouth shapes cycle deterministically every `6–7 frames` (~4.5 syllables/sec) paired with subtle `2deg` head nods.
6. **Articulated 5-Finger Hands & Locked Prop Sockets:**
   - Every hand renders sculpted palm, opposable thumb, and separated curved finger contours with `1.3px` finger lines.
   - Props (`coffee_cup`, `phone`, `flashlight`, `money_bill`, `knife`, `clipboard`, `burger`) mount directly inside the hand's local SVG `<g>` transform so they NEVER slide or detach during movement.
7. **4 Full Camera Angles:**
   - `front`, `three_quarter` (signature default for 70% of cinema shots), `profile`, and `back`.
8. **Deterministic 2D SVG Kinematics (Zero Three.js Axis Bugs):**
   - Pure SVG clockwise-positive degrees around exact anatomical pivot points (`shoulder -> elbow -> wrist`, `hip -> knee -> ankle`).
   - Built-in action presets: `idle_alive`, `walk_cycle`, `walk_and_hold`, `sit_relaxed`, `lean_forward`, `talk_gesturing`, `point_accuse`, `cross_arms`, `hands_on_hips`, `shiver`, `shock_recoil`, `phone_call`, `slam_table`, `sip_drink`.
