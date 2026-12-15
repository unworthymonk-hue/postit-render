# Extending the studio

## A new monster (`studio/monsters.py`)
Copy `Vendor` or `Shade` and set `kind`, `home` (position, turn), `base_z`, `face_local` (eyes, in body space), `close_z`/`close_h` (close-up framing: centre height, visible height; keep the mouth above 30 percent of the frame so captions do not cover it), `rest_spread`, `MOODS`.
Implement `build()` (use `core.toon`, `core.flat`, `core.mesh`, `core.superellipsoid`, `core.capsule`, `core.tube`, `core.disc`, `core.box`; `self.add_arm(...)` for arms; `face.Surface` for features on a curved head), `eyes(mood, t)`, `mouth(level, t)`, `face_points(depsgraph)`, `idle(total, rng)`.
Register it in `MONSTERS`, then add its speaker name to `SPEAKERS` and `MONSTERS` in `studio/script_io.py`. Run `check` on a script that uses it.
Give every new monster: a silhouette readable at thumbnail size, one glowing or accent-colored feature, and a mouth that clearly opens.

## A new location (`studio/sets.py`)
Write `_name(frames, rng)` that calls `_world(color)` and builds floor, back wall and set dressing behind the characters (they stand near y=0, camera in front at negative y; keep dressing within about 3 m of the middle).
Add at least one practical light with a `core.halo` glow card. Register it in `build()` and in `SETS` in `studio/script_io.py`.

## Your own painted or generated backdrop (`set: plate`)
Add `# set: plate` and `# plate: backdrop.png` to the script (image next to the script). 9:16 or taller, ideally 1080x1920 or more.
The picture sits behind the characters on a flat card with a dark floor in front, so: paint the light as coming from front-left-above, keep ground shadows out of the area where the characters stand, leave the lower third calmer for captions.
Backdrops are flat, so the camera push has no parallax on them.

## Colors, captions, speed
`studio/config.py`: `WREN` (colors), `CAPTION` (size, height, colors), `OUTLINE_PX`, `TOON_STOPS`, `SIZES`, `SAMPLES`.
