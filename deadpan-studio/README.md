# Deadpan Studio

Makes vertical (9:16) animated horror-comedy videos on **your own computer** with **Blender** (free).
Original hero (Wren), four original monsters (vending machine, shade, bogle, lurker) plus your own by a small JSON file, rainy-street and bedroom sets, your own backdrops, captions, lip-sync, rain, glow, outlines.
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

## 5. Use it as an AI skill
This folder is a ready skill. Zip it with the folder `deadpan-studio` at the top level (the supplied `deadpan-studio.zip` already is).
* **Claude (web or desktop):** open Customize > Skills (claude.ai/customize/skills), add or upload a skill, choose the ZIP and switch it on. Code execution must be enabled.
* **Claude Code:** copy the folder to `~/.claude/skills/deadpan-studio/`.
* **Other AI tools:** paste `SKILL.md` as the instructions and attach the whole folder.
Then give the AI your script and voiceover. It writes `script.txt`, checks it, and gives you the commands above. It does not render for you; you render on your PC.

## 6. Honest status
The code was run end to end (scenes, lip-sync, captions, audio, gates, framing and outline checks) on Blender 4.5, 5.2 and 5.3. Version 1.1 was tuned after a real render of the demo came back (see `CHANGES.md`).
Nothing has been rendered where the code was written, so every new look is first judged on your PC. Send back preview pictures and say what looks wrong.

You can also open `scene.blend` and press Render > Render Animation: it is set up for a 1080x1920 video with the voice (saved next to the .blend).

If a command fails, copy the red text and send it back. Blender not found? Set the `BLENDER` environment variable to the full path of Blender.
