# InkCraft 2D Cinema — Reference-Free Visual Specification Bible

This specification mathematically defines every visual law of the **InkCraft 2D Cinema** style so any AI can produce consistent, broadcast-grade 2D animated videos **without a single external reference image**.

---

## 1. Signature Character Style: "InkCraft 2D" (Unique & Elevated)

Never draw generic round egg-heads, stick-figure arms, flat unshaded flash puppets, or muddy pure-black `#000000` outlines. Every character follows these 6 exact rules:

### 1.1 Sculpted Proportions Table (Normalized to `1000` Vertical Units)

| Archetype | Total Height | Head Height | Head Shape | Shoulder Width | Torso Taper | Limb Thickness |
| --- | --- | --- | --- | --- | --- | --- |
| **Kid / Youth Hero** | `420u` | `155u` (`37%`) | Sculpted squircle-jaw (soft rounded cheeks, subtle tapered chin, never a plain circle) | `124u` | Slight A-line jacket/hoodie | Arms `30u`, Legs `36u` |
| **Teen / Young Adult** | `485u` | `150u` (`31%`) | Defined soft-angular jaw + subtle cheekbone plane | `146u` | Athletic V-to-straight | Arms `32u`, Legs `38u` |
| **Adult / Mentor** | `530u` | `148u` (`28%`) | Structured jaw + subtle brow ridge | `162u` | Tailored coat/shirt taper | Arms `35u`, Legs `42u` |
| **Towering / Villain / Brute** | `620u` | `144u` (`23%`) | Narrow tall or heavy squared jaw | `230u` | Dramatic broad-shoulder wedge | Arms `50u`, Legs `54u` |
| **Elder** | `475u` | `146u` (`31%`) | Soft rounded jaw, gentle posture stoop (`+4deg`) | `144u` | Layered cardigan/robe drape | Arms `32u`, Legs `38u` |

### 1.2 Variable Chromatic Ink Hierarchy (ZERO Harsh `#000000` Everywhere)

Use deep chromatic ink that harmonizes with moody cinema lighting:
- **Primary Outer Silhouette Contour:** `#14111A` (deep obsidian-violet ink), stroke width **`3.2px`** (at 1080p scale), `strokeLinejoin="round"`, `strokeLinecap="round"`.
- **Internal Clothing Folds, Seams, Collar & Pockets:** `#231E2E`, stroke width **`1.8px`**.
- **Anatomical Micro-Details (Finger divisions, shoe laces, cuff stitches, hair strand accents):** `#2B2538`, stroke width **`1.3px`**.
- **Facial Skin-Tinted Ink (Subtle nose bridge/dot, ear interior curl, philtrum/lip crease):** Darken base skin hex by `38%` (e.g., `#5C3B31` for warm medium skin), stroke width **`1.5px`**.
- **Cel-Shadow & Rim-Light Masks:** `stroke="none"` (pure crisp shapes clipped cleanly inside the outer contour).

### 1.3 Mandatory 3-Tone Cel + Soft-Rim Lighting Shader (Built Into Every Part)

Every character head, torso, and limb MUST have 3 tonal layers clipped inside its silhouette:
1. **Base Fill (Tone 1):** Subtle vertical/diagonal SVG `<linearGradient>` (top `5%` lighter, bottom `8%` deeper) — never dead flat single-hex plastic.
2. **Directional Key-Light Shadow Crescent (Tone 2):** Clipped crescent or side-plane shadow opposite the scene's key light direction (`lightDir = 'left' | 'right' | 'top'`), filled with `rgba(18, 14, 34, 0.28)` (cool night/noir) or `rgba(42, 20, 14, 0.24)` (warm interior) so characters carry real 3D volume in pure 2D.
3. **Cinema Rim-Light Edge Highlight (Tone 3):** A `2.4px` crisp inner-edge highlight stroke along the side facing the practical/key light (`#FFD89B` for warm amber lamps, `#8CE2FF` for moonlight/monitors, `#FF7A7A` for horror/danger), opacity `0.55–0.85`. This single detail separates $50M animated cinema from amateur vector cartoons.

### 1.4 Expressive Eyes, Heavy Lids & Articulated Hands
- **Eyes:** Large, high-clarity almond-ovals (`~26%` of head width each, spaced cleanly apart — NEVER touching cartoon eyeballs!). Thick tapered upper eyelash arc (`4.0px`), colored iris with top-half darker gradient, crisp pupil, and **two specular catchlights** (one primary `3.5px` top-left dot + one tiny `1.6px` secondary bottom-right dot).
- **Eyelid Masking System:** Emotion is driven by opaque skin-toned upper and lower eyelid clip-masks + independent curved eyebrows (`deadpan` heavy 38% upper lid drop, `skeptical` asymmetric brow+lid, `angry_v` steep inward V-cut, `shocked` wide sclera showing all around iris, `tired` outer droop, `smug` bottom cheek lift, `closed_blink`).
- **Articulated Hands:** Never draw featureless circles or mittens. Every hand has a sculpted palm, opposable thumb, and 3–4 cleanly separated curved finger contours with `1.4px` knuckle/finger lines, plus a locked `<g id="prop-socket">` so mugs, phones, knives, wallets, or flashlights move with zero detachment.

---

## 2. Ultra-Detailed 2D World Architecture Specification

Every 2D background MUST look like a painted/illustrated television animation layout — NEVER an empty room with 2 flat rectangles.

### 2.1 The 5-Plane Parallax Stack

| Plane | Z-Depth | Parallax Multiplier | Optical Blur | Contents |
| --- | --- | --- | --- | --- |
| **Plane 0: Sky & Far Horizon** | Far | `0.15x` | `1.5px` (optional) | Gradient night/dusk sky, stylized clouds, moon/stars, distant city/tree silhouettes |
| **Plane 1: Architectural Shell** | Mid-Far | `0.50x` | `0px` | Perspective walls, ceiling beams, baseboards, wainscoting, windows showing Plane 0, floor perspective grid (wood planks, tiles, asphalt) |
| **Plane 2: Midground Set & Props** | Hero-Back | `0.85x` | `0px` | Furniture (booths, counters, shelves, lockers, desks, appliances), framed art, wall clocks, menu boards, lamps, practical fixtures |
| **Plane 3: Character Acting Stage** | Hero | `1.00x` | `0px` | Animated `InkCraft2DCharacterRig` cast, grounded elliptical contact shadows, foreground tables/chairs that characters sit behind |
| **Plane 4: Foreground Frame** | Near-Lens | `1.35x` | `2.5px–4.0px` | Subtle edge-framing elements strictly in outer 12% of frame (table corner, lamp cord, window frame edge, tree branch, blurred cup) — NEVER blocking faces |

### 2.2 Mandatory Environmental Density Rule (12–20 Details Per Set)

Every single interior or exterior 2D set MUST include:
1. **Architectural Trim:** Baseboards, ceiling molding/beams, door frames with handles/hinges, window sashes with diagonal glass reflection glints.
2. **Surface Textures (Procedural SVG `<pattern>`):** Wood floorboard planks with seams + staggered end-joints; ceramic kitchen/bathroom tiles with grout; brick/concrete wall courses; gingham or striped booth/wallpaper accents.
3. **Rule-of-3s Clutter Clusters:** Never place isolated lonely props. Group realistic micro-props (e.g., on a diner table: burger plate + napkin dispenser + ketchup/mustard bottles + steaming mug; on a desk: monitor + keyboard + mousepad + lamp + stacked books + mug + tangled power cables below).
4. **Grounded Contact Shadows:** Every piece of furniture, prop, and character foot MUST sit on a soft dark elliptical contact shadow (`rgba(10, 8, 18, 0.45)`, blurred `4px`) so nothing floats.

---

## 3. 2D Cinema Lighting & Blend-Mode Compositing Stack

Stack these exact layers from bottom to top inside every shot:

1. **Base World & Characters** (`mixBlendMode: 'normal'`) — Rich, slightly desaturated mid-tone colors (never neon `#00FF00` or pure `#FFFFFF` walls; keep white walls at `#D8D4CC` in daylight or `#8E95A8` at night so light highlights actually glow!).
2. **Multiply Darkness Veil** (`mixBlendMode: 'multiply'`) — Full-frame tinted darkness gradient (`#182038` at `0.55–0.75` opacity for night/thriller; `#2E1F18` at `0.35–0.50` for warm cozy interiors) that instantly unifies characters and background into one atmospheric space.
3. **Practical Volumetric Light Cones** (`mixBlendMode: 'screen'`) — Soft trapezoidal SVG `<linearGradient>` cones radiating downward from pendant lamps, streetlamps, windows, or forward from monitors/TVs, fading smoothly to `0%` opacity.
4. **Elliptical Floor & Surface Light Pools** (`mixBlendMode: 'screen'` or `'soft-light'`) — Radial gradients projected onto tables, floors, and sidewalks directly beneath every practical light source.
5. **Atmosphere & Weather VFX** — Rain streaks + puddle splashes, dust motes strictly visible inside light cones, rising coffee/food steam, or CCTV scanlines.
6. **Cinema Finish Overlay** — Radial edge vignette (`rgba(6, 5, 12, 0.48)` at corners) + subtle deterministic SVG fractal-noise film grain (`opacity: 0.04`).

---

## 4. Curated Cinema Color Palettes (Ready to Use)

| Mood Preset | Sky / Wall Base | Shadow / Veil (`multiply`) | Key Practical Light (`screen`) | Rim Highlight Accent |
| --- | --- | --- | --- | --- |
| `rainy_street_noir` | `#0F1624` -> `#1C283D` | `#121B30` (`0.68`) | `#FFB35C` (amber streetlamp) | `#7CCBFF` (cool rain rim) |
| `warm_diner_night` | `#2B2326` / `#3D3234` | `#21171B` (`0.52`) | `#FFA64D` (pendant cone) | `#FFD79A` (warm table rim) |
| `fluorescent_kitchen` | `#C8D0CE` / `#9DA8A6` | `#2E3B3E` (`0.22`) | `#E8F8FF` (cool overhead tube) | `#FFFFFF` (steel edge rim) |
| `cozy_lamp_interior` | `#2A252E` / `#4A3F3A` | `#1F1824` (`0.56`) | `#FFBE6B` (table lamp glow) | `#FFE0A8` (soft golden rim) |
| `midnight_bedroom_screen` | `#141929` / `#1E2538` | `#0E1324` (`0.72`) | `#5CE1FF` (monitor cyan glow) | `#8CF0FF` (cyan face rim) |
| `golden_classroom` | `#D9C8A9` / `#8C7458` | `#3B2E1E` (`0.20`) | `#FFE3A3` (sunbeam window) | `#FFF0C2` (warm sun rim) |
| `crimson_tension` | `#240E12` / `#3B151B` | `#380A10` (`0.62`) | `#FF4D4D` (red alarm/hell glow) | `#FF8A8A` (crimson rim) |
| `stormy_alley` | `#17202B` / `#263342` | `#111A26` (`0.65`) | `#99C2FF` (lightning/moon) | `#C7E0FF` (silver rim) |
