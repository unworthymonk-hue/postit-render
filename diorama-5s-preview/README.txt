THE KEEPER  /  NORTHERN ITALY, AD 536
Five seconds • 1920 × 1080 • 30 fps • frames 0–149 • silent H.264

GET STARTED
Extract the entire folder. Use Node.js 22.12+ or Node.js 24 LTS with npm.
Open a terminal in the directory containing package.json.

  npm install
  npm run preview

Vite opens the local viewer. Press Play or drag the timeline. Changing the
weather redraws the selected frame. Play advances one frame per tick, so a
slow machine may preview below 30 fps. The file always plays at 30 fps.
Close the server with Ctrl+C. Do not open index.html as a file URL.

RENDER LOCALLY
  npm run render
  npm run render -- --weather=HEAVY_SNOW

Alternatively double-click render.bat on Windows or run sh render.sh on
macOS/Linux. Both install dependencies if node_modules is absent. The first
render downloads Playwright's matching Chromium build if missing. Internet
is needed for package installation and this first browser setup. On a minimal
Linux system, install required libraries with npx playwright install-deps chromium.

The renderer starts and closes its own server. Frames stream over a pipe.
The result replaces out/preview_5s.mp4 on successful completion. FFmpeg is
provided by the platform npm package. To override it, set FFMPEG_PATH to
the full path of an FFmpeg executable with libx264 support.

If hardware WebGL fails the render retries from frame 0 with SwiftShader.
Force that mode with npm run render -- --software
A blank frame or a detected WebGL error stops a failed pass.

WEATHER
ASH_VEIL (default), CLEAR_SPRING, FREEZING_DRIZZLE, HEAVY_SNOW,
INTERIOR_HEARTH, SUN_RETURN. All six are treatments of the same exterior.
The hearth option tests ember drift and amber light in this set.
An interactive selection does not change the separate CLI render.

IMPLEMENTATION
All artwork is generated at runtime. The camera follows the lane, passing
the fence as the Keeper walks. The last heel lands on frame 110. The head
then lifts into the fading light. The visible disc is an art-directed sky
element. An independent 96–99 degree raking key keeps the shadows lateral
while the disc stays inside a 35 mm field of view.

In the paused preview, window.setFrame(110) seeks directly. window.FPS is
30 and window.TOTAL_FRAMES is 150. Wind, foot contacts, exhalations, the
ink puppet and grain use frame data only. No audio, external artwork,
downloaded models, pre-rendered frames or full timeline are required.
