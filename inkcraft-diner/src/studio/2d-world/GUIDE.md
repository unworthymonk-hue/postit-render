# Ultra-Detailed 2D Architectural Worlds

Build rich, cinema-grade **5-Plane Parallax 2D Worlds** where every room, street, diner, classroom, kitchen, or hallway feels illustrated by a veteran animation background director—NEVER flat programmer rectangles or sterile empty walls.

Import and expand `modules/2d-world/Detailed2DWorldKit.tsx` directly.

## Core 2D World Architecture Laws

1. **5-Plane Parallax Separation (Mandatory on Every Scene):**
   - `Plane 0 (Sky & Exterior Horizon, 0.15x)`: Multi-stop atmospheric sky gradient, layered dark clouds/trees/rooftops, moon or distant glowing windows.
   - `Plane 1 (Architectural Shell, 0.50x)`: True 1-point or 2-point 2D perspective floor (wood planks, checkered tiles, wet asphalt), walls with wainscoting/baseboards/crown molding, ceiling beams, and windows opening onto Plane 0.
   - `Plane 2 (Set Furniture & Storytelling Props, 0.85x)`: Detailed booths, counters, shelves, framed art, hanging lamps, wall clocks, menu boards, appliances, stacked books, cables, mugs—following the **12–20 Environmental Details Rule**.
   - `Plane 3 (Character Stage, 1.00x)`: Grounded `InkCraft2DCharacterRig` cast with elliptical contact shadows and foreground tables/chairs that overlap seated legs cleanly.
   - `Plane 4 (Foreground Edge Framing, 1.35x, subtle 2.5–3.5px blur)`: Strictly outer 12% of frame (blurred doorway edge, streetlamp pole, foreground booth corner) adding rich cinema depth without ever blocking faces.
2. **Procedural SVG Surface Textures (Zero Flat Solid Walls):**
   - Always use crisp SVG `<pattern>` or perspective line grids for:
     - **Perspective Checkered Diner Tile** (alternating warm slate `#2A272D` and muted cream `#8E867B` converging to a horizon vanishing point)
     - **Hardwood Floorboards** (perspective plank seams + subtle wood grain streaks)
     - **Wet Night Asphalt** (dark blue-grey sheen + vertical reflections of warm windows and neon signs)
     - **Subway/Kitchen Tile** (grout grid + bold horizontal crimson/navy accent stripe)
3. **Environmental Storytelling & Rule-of-3s Clutter:**
   - Group realistic micro-details naturally: e.g., diner table = burger on plate + ketchup/mustard bottles + metal napkin dispenser + steaming mug; bedroom desk = glowing monitor + keyboard + mousepad + lamp + stacked books + mug + hanging wall shelf.
4. **Value Discipline for Lighting Contrast:**
   - Never paint background walls pure `#FFFFFF` or pitch `#000000`. Keep lit interior walls in muted mid-tones (`#3D3438`, `#4A423C`, `#2B3446`) so `Lighting2DRig` volumetric light cones and elliptical floor pools pop dramatically!
