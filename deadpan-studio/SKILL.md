---
name: deadpan-studio
description: Makes vertical 9:16 animated horror-comedy videos with an original deadpan kid hero (Wren), two original monsters and rainy-street, bedroom or custom-backdrop sets, rendered locally in Blender from a timed script and voiceover. Use for the 10-second quality test, a new episode, a new monster or location, or tweaks to acting, camera, lighting, captions or the rig. The AI writes files and local commands only; it never renders.
---

# Deadpan Studio

A Blender + Python pipeline. Characters are real 3D (simple shapes, toon shading from real lamps, inverted-hull outlines).
Faces are flat features wrapped onto a curved head, so head turns are true 3D. Everything is driven by two text files:
a timed script and a shot list (`projects/NAME/shotlist.json`). Same inputs give the same video.

## Rules that never bend
1. **Never render, and never run Blender, in the AI environment.** Write or edit files, then give the user exact local commands. The user renders on their own PC.
2. **Never claim the look is verified.** Say what was checked (code runs, framing, outlines, gates) and what was not (colors, light strength, shading) until the user sends back preview images.
3. **Originals only.** Do not copy characters, monsters, sets, logos or catchphrases from existing shows, films, games or channels, and never mention third-party reference videos. Folklore and new inventions are fine; trademarked villains are not.
4. **Gates are mandatory.** Quality test first. Full videos: script + voice, preview, approve visual, acting, approve acting, final. Never edit `approvals.json` or skip a gate.
5. **A full video needs both a timed script and its voiceover.** If either is missing, ask for it. Only the demo is exempt.

## Commands (run by the user, in this folder)
Windows `studio.bat ...`  |  Mac/Linux `sh studio.sh ...`

| Step | Command |
|---|---|
| 0. Quality test (always first) | `demo`  (or double-click `RUN_DEMO.bat`) |
| 1. Intake gate | `new NAME script.txt voice.wav` |
| 2. Visual preview + rig file | `preview NAME`, then `approve NAME visual` |
| 3. Tweak | edit `projects/NAME/shotlist.json`, run `preview NAME` again |
| 4. Rig / acting gate | open `projects/NAME/scene.blend`, move `CTRL_` objects; `acting NAME` (add `--use-blend` for hand edits), watch it, `approve NAME acting` |
| 5. Final | `final NAME` (add `--use-blend` if hand-edited) |
| Anytime | `check NAME` (layout check, no rendering) |

## Intake: ask for these
Premise in one line; monster (`vendor`, `shade`, or a new one: guides/extending.md); set (`street`, `bedroom`, `plate` + a 9:16 image);
the voiceover file (wav or mp3); the timed script (`templates/script_template.txt`; help the user get timestamps from their voiceover if needed);
whether Wren ends on the score-paddle punchline (`# punchline: 2/10`).

## Turning feedback into edits
| User says | Change |
|---|---|
| cut faster / slower, different angle | shot `start`/`end`/`camera` in `shotlist.json` (guides/shotlist.md) |
| more or less camera push | shot `"push"` (1.0 = locked, 1.15 = strong) |
| acting, expression, glance | `beats` (guides/acting.md) |
| too dark / too bright | key light in `studio/sets.py` `_lights`; `TOON_STOPS` and `spill` in `studio/config.py`, `studio/core.py toon()` |
| outline too heavy / light | `OUTLINE_PX` in `studio/config.py` |
| captions size / color | `CAPTION` in `studio/config.py` |
| Wren's colors | `WREN` in `studio/config.py` |
| render too slow | `SIZES`, `SAMPLES` in `studio/config.py` |
| new monster / location | guides/extending.md |

After every change tell the user exactly which command to run next and what to look at (guides/checklist.md).
When the user sends back a render or preview pictures, look at them against guides/visual_standard.md, say plainly what works and what does not, fix the specific things, and never claim a fix is verified until they render again.

## Where things are
`run.py` entry | `studio/pipeline.py` commands and gates | `studio/director.py` builds the scene | `studio/hero.py` Wren rig | `studio/face.py` face system |
`studio/monsters.py` | `studio/sets.py` locations, rain | `studio/camera.py` shots, captions | `studio/audio.py` lip-sync | `studio/script_io.py` script check and auto-director |
`studio/checks.py` layout checks | `guides/` how-tos | `demo/` the 10-second test.

## Guides
visual_standard.md (the look as a spec) | acting.md (every action) | shotlist.md (format, cameras) | extending.md (monsters, sets, backdrops) | checklist.md (review and troubleshooting)
