# Reviewing a preview

Look at `preview.html` on a phone-sized window, then `scene.blend`.
* Is every face readable at thumbnail size? Is the eye line clear of the captions?
* Is the outline visible but not heavy? Does it look the same weight near and far?
* Is the light motivated (lamp, window, glass, headlamp)? Is the accent color clear? Is anything blown out or muddy?
* Is the monster's silhouette distinct from the background? Is Wren's paddle fully in frame on the punchline?
* In `scene.blend`: move `CTRL_head`, `CTRL_shoulder_R/L`, `CTRL_elbow_R/L`, `CTRL_hips` and check nothing breaks apart.
* Acting video: does the deadpan hold long enough? Does the cut rhythm feel like 1.5 to 3 seconds per shot? Do mouths match the voice?

## Troubleshooting
| Problem | Try |
|---|---|
| "Blender was not found" | install Blender 4.5 LTS or newer; set `BLENDER` to the full path of blender.exe |
| render is slow | lower `SAMPLES` / `SIZES` in `studio/config.py` |
| picture too dark | raise the key light in `studio/sets.py` (`_lights`) or the shadow value in `TOON_STOPS` |
| lit areas blown out | lower `spill` in `studio/core.py` `toon()` or the key light |
| characters look black | send a screenshot of the Blender console; do not guess |
| "approval" errors | something changed after the preview; run it again |
| no sound in the video | check the voice file plays; re-export as wav |
