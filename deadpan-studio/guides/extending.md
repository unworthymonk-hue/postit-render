# Extending the studio

## A new monster with no code (recommended)
Copy `monsters/_template.json` to `monsters/NAME.json` and change the values; the file name is the monster's name and its speaker name in uppercase.

| field | meaning |
|---|---|
| `skin`, `claw`, `glow`, `light` | body color, claw/horn color, eye glow color, color of the light it casts (`#RRGGBB`) |
| `scale` | 0.6 to 1.6 |
| `torso`, `head` | half-sizes x, y, z in metres (torso 0.08-0.8, head 0.1-0.5) |
| `legs` | leg length 0.15 to 0.9 |
| `arm` | upper arm length, forearm length, arm radius |
| `eyes`, `eye_size`, `pupil` | 1 to 3 eyes, 0.6 to 1.8, `slit` or `round` |
| `crown` | `horns`, `antennae`, `ears` or `none` |
| `teeth` | tooth length 0 to 0.05 (0 = no teeth), `rim` 0 to 3 |

Check it without Blender: `python scripts/check_script.py --check-monster NAME`. Then use `# monster: NAME` and the speaker `NAME` in the script, run `check`, and look at the preview. Built-in examples: `shade`, `bogle`, `lurker`.

## A new monster in code (advanced, easy to get wrong without rendering)
Copy `Vendor` in `studio/monsters.py`; set `kind`, `home`, `base_z`, `face_local`, `close_z`/`close_h` (keep the mouth above 30 percent of the frame), `top`, `MOODS`; implement `build()`, `eyes(mood, t)`, `mouth(level, t)`, `face_points(depsgraph)`, `idle(total, rng)`. Add the name to `make()` and `roster.monster_names()`.

## A new location (`studio/sets.py`)
Write `_name(frames, rng)` that calls `_world(color)` and builds floor, back wall and set dressing behind the characters (they stand near y=0, camera in front at negative y; keep dressing within about 3 m of the middle).
Add at least one practical light with a `core.halo` glow card. Register it in `build()` and in `SETS` in `studio/script_io.py`.

## Your own painted or generated backdrop (`set: plate`)
Add `# set: plate` and `# plate: backdrop.png` to the script (image next to the script). 9:16 or taller, ideally 1080x1920 or more.
The picture sits behind the characters on a flat card with a dark floor in front, so: paint the light as coming from front-left-above, keep ground shadows out of the area where the characters stand, leave the lower third calmer for captions.
Backdrops are flat, so the camera push has no parallax on them.

## Colors, captions, speed
`studio/config.py`: `WREN` (colors), `CAPTION` (size, height, colors), `OUTLINE_PX`, `TOON_STOPS`, `SIZES`, `SAMPLES`.
