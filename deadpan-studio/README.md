# Deadpan Studio

Makes vertical (9:16) animated horror-comedy videos on **your own computer** with **Blender** (free).
Original hero (Wren), two original monsters, rainy-street and bedroom sets, captions, lip-sync, rain, glow, outlines.
Everything is code, so the same script and voiceover give the same video every time.

## 1. One-time setup
1. Install Blender from https://www.blender.org/download/ (4.5 LTS or newer; tested on 4.5, 5.2 and 5.3).
2. Unzip this folder anywhere.

## 2. Run the 10-second quality test first
* **Windows:** double-click `RUN_DEMO.bat`  (if Windows warns, choose *More info → Run anyway*).
* **Mac / Linux:** open Terminal in this folder and run `sh run_demo.sh`.

You get `projects/demo/preview.html` (a still from every shot) and `projects/demo/demo_10s.mp4`.
The demo voice is a synthetic blip-voice so you can see the lip-sync; real videos use your own voiceover.
It prints each frame as it finishes. If it is slow, lower `SIZES` / `SAMPLES` in `studio/config.py`.

## 3. Make a full video
Use `studio.bat` on Windows (`sh studio.sh` on Mac/Linux) in this folder. Put your script and voiceover (wav or mp3) next to it.

    studio.bat new myvideo script.txt voice.wav     checks the script + voice, makes projects/myvideo
    studio.bat preview myvideo                      stills + scene.blend  -> open preview.html, open scene.blend
    studio.bat approve myvideo visual               after you have looked
    studio.bat acting myvideo                       small video with sound -> watch projects/myvideo/acting.mp4
    studio.bat approve myvideo acting               after you have watched
    studio.bat final myvideo                        projects/myvideo/final.mp4  (1080x1920)

`final` refuses to run until both approvals match the current files. Any change invalidates them.
A full video needs **both** a timed script and its voiceover. See `templates/script_template.txt`.

## 4. Tweak
* **Shots, timing, expressions:** edit `projects/myvideo/shotlist.json` (see `guides/shotlist.md`, `guides/acting.md`), then `preview` again.
* **Pose the rig by hand:** open `projects/myvideo/scene.blend`, move the `CTRL_` objects, save, then use `acting myvideo --use-blend` and `final myvideo --use-blend`. Your edits are never overwritten.
* **Look:** colors, outline, caption style, render size are in `studio/config.py`.

## 5. Honest status
The code was run end to end (building scenes, lip-sync, captions, audio, gates, framing and outline checks) on Blender 4.5, 5.2 and 5.3, **but nothing was rendered** where it was written.
So colors, light strength and shading are untested on screen. Expect a few tweak rounds: send back the preview pictures and say what looks wrong.

If a command fails, copy the red text and send it back. Blender not found? Set the `BLENDER` environment variable to the full path of Blender.
