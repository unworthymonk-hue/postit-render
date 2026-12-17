# Changes

## 1.2
* Spec-driven creatures: four monsters (`vendor`, `shade`, `bogle`, `lurker`) and any number of your own from a small JSON file in `monsters/`; checked without Blender.
* `scripts/check_script.py`: validates a script and shows the shot plan without Blender, converts an SRT into a script, checks monster specs.
* New `guides/style_bible.md` (the locked look) and `guides/episode_writing.md`; SKILL.md rewritten as the final instruction layer with a consistency lock.
* The auto-director never cuts to the same camera twice in a row; wide and two-shots allow for tall monsters.

## 1.1 (after the first real render of the demo)
* Wren is moved off-screen in monster-only shots, so he is never half-cropped at the frame edge.
* Two-shots are tighter (characters about 40 percent bigger); the paddle's extra width is only allowed once the paddle is up.
* The low-angle monster shot is lower and tighter.
* Sets are 20 percent darker than the characters (`SET_DIM`), so characters read better against the street.
* Wet-ground smudges replaced by soft pools of light; rain is denser; Wren's nose is bigger so it shows in profile.
* `scene.blend` now carries the 1080x1920 video and sound settings, so rendering it from the Blender window gives a video with the voice.
* New layout check: Wren must not be half in frame in monster-only shots.

## 1.0
First release.
