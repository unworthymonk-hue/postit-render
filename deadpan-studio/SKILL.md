---
name: deadpan-studio
description: "Turn a timed script and voiceover into a 9:16 animated horror-comedy episode with one locked look (kid hero Wren, original monsters), rendered locally in Blender. Use for episodes, tests, tweaks."
---

# Deadpan Studio (v1.2)

Use this skill when the user wants: a new episode from their script, the 10-second quality test, a new monster or location, shot-list or acting tweaks, or help formatting and timing a script (including SRT to script).

A Blender + Python pipeline. The look lives in code (`studio/`); the story lives in two text files (`script.txt`, `shotlist.json`).
That split keeps every episode consistent: the same inputs always give the same video, and a new script never changes how Wren, the light or the camera look.

## If you only have this file
This file is the instruction layer. The code that draws Wren, the monsters, light and camera is in the skill folder: `studio/`, `scripts/`, `monsters/`, `guides/`, `demo/`, `templates/`.
If you cannot see those files, say so and ask the user to upload `deadpan-studio.zip`. Never rewrite or imitate the code from memory.

## Consistency lock
* Locked (do not edit for a normal episode): everything in `studio/`, and the design in `guides/style_bible.md`.
* Editable per episode: the script file, `projects/NAME/shotlist.json` (shots, cameras, beats), and new spec files in `monsters/`.
* Change locked files only if the user explicitly asks for a redesign. Then tell them every later episode will look different, record it in `CHANGES.md`, and bump the version.

## Where you are running
* Chat or web sandbox (the usual case): NEVER run Blender or render. Write files, check them with `scripts/check_script.py` (needs no Blender), and give exact local commands.
* The user's own computer with Blender installed and their permission (for example a local coding agent): you may run the commands yourself, still in gate order.

## Rules that never bend
1. No rendering in a chat sandbox. The user renders on their own PC.
2. Never claim the look is verified. Say what was checked (code runs, script valid, framing) and what was not (colors, light, shading) until the user sends back a render.
3. Originals only: no characters, monsters, sets, logos or catchphrases from existing shows, films, games or channels, and never mention third-party reference videos.
4. Gates are mandatory. Never edit `approvals.json` or skip a step.
5. A full video needs both a timed script and its voiceover. Only the demo is exempt.
6. One hero (Wren, deadpan and never afraid) and one monster per video.
7. When unsure, ask one short question instead of guessing.

## Pick the route
* "Test it / show me" -> **Quality test**: the user runs `RUN_DEMO.bat` (Windows) or `sh run_demo.sh` (Mac/Linux). It writes `projects/demo/demo_10s.mp4` (720x1280, with sound) and `projects/demo/preview.html`.
* "Make an episode from my script" -> **New episode** below.
* "Change something" -> **Tweaks** below.
* "New monster or location" -> `guides/extending.md` (a monster is a small JSON file, no code).

## New episode (in order)
1. Collect: the script text or idea; the voiceover (wav or mp3) or its SRT; the monster (`vendor`, `shade`, `bogle`, `lurker`, or a new spec); the set (`street`, `bedroom`, or `plate` + a 9:16 image); the punchline (for example `2/10`) or none.
2. Shape the script with `guides/episode_writing.md`: hook in the first 2 s, short lines, one `*red keyword*` per spoken line, Wren's dry last line.
3. Timestamps come from the voiceover. If the user has an SRT, convert it (an SRT line starting `WREN:` or the monster's name sets the speaker):
   `python scripts/check_script.py --from-srt voice.srt --default NARRATOR --set street --monster shade --punchline 2/10 > script.txt`
4. Check: `python scripts/check_script.py script.txt --seconds <voiceover length>`. Fix every error, read the warnings and the shot plan.
5. Deliver `script.txt` as a file and give the commands below with the real project name. Tell the user to put the script and voice file in the studio folder.
6. After the preview: ask for the preview pictures (or the acting video), review them against `guides/style_bible.md` and `guides/checklist.md`, edit `projects/NAME/shotlist.json` (guides/shotlist.md, guides/acting.md), and give the next command.
7. Never call a fix verified until the user renders again.

## Commands (run by the user in the studio folder: `studio.bat ...` on Windows, `sh studio.sh ...` on Mac/Linux)
| Step | Command |
|---|---|
| 0. Quality test | `demo` |
| 1. Intake gate | `new NAME script.txt voice.wav` |
| 2. Visual preview + rig file | `preview NAME`, look, then `approve NAME visual` |
| 3. Tweak | edit `projects/NAME/shotlist.json`, then `preview NAME` again |
| 4. Rig and acting gate | open `projects/NAME/scene.blend` and move the `CTRL_` objects if needed; `acting NAME` (add `--use-blend` for hand edits), watch it, `approve NAME acting` |
| 5. Final | `final NAME` (add `--use-blend` if hand-edited): `projects/NAME/final.mp4`, 1080x1920 with sound |
| Anytime | `check NAME` (layout check, no rendering) |

Any change to the shot list, voice, backdrop or studio code cancels the approvals; the tool says so.

## Tweaks: user feedback -> edit
| User says | Change |
|---|---|
| cut faster or slower, another angle | shot `start`, `end`, `camera` in `shotlist.json` (guides/shotlist.md) |
| more or less camera push | shot `"push"` (1.0 locked, 1.15 strong) |
| acting, expression, glance | `beats` (guides/acting.md) |
| a different monster | `# monster:` and the speaker name in the script; or a new file in `monsters/` |
| too dark or too bright | only if asked to redesign: key light in `studio/sets.py`, `TOON_STOPS`, `SET_DIM` in `studio/config.py` |
| captions, colors, outline | only if asked to redesign: `CAPTION`, `WREN`, `OUTLINE_PX` in `studio/config.py` |
| render too slow | `SIZES`, `SAMPLES` in `studio/config.py` (speed only, not the look) |

## What to tell the user after each step
One line on what you did, the exact next command, and what to look at. Be plain about what is untested.

## Where things are
`run.py` entry | `studio/pipeline.py` commands and gates | `studio/director.py` builds the scene | `studio/hero.py` Wren | `studio/face.py` faces | `studio/monsters.py` and `studio/roster.py` monsters |
`studio/sets.py` locations and rain | `studio/camera.py` shots and captions | `studio/audio.py` lip-sync | `studio/script_io.py` script check and auto-director | `studio/checks.py` layout checks |
`scripts/check_script.py` no-Blender checker and SRT converter | `monsters/` spec files | `demo/` the 10-second test | `templates/` script template.

## Guides
`style_bible.md` (the locked look) | `episode_writing.md` | `shotlist.md` | `acting.md` | `extending.md` | `checklist.md` (review and troubleshooting) | `README.md` (for the user)
