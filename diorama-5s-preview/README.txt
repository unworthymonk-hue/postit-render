536 AD Diorama - 5-second preview (Stage 1)

REQUIREMENTS
- Node.js 18 or newer (check: node -v)
- FFmpeg on your PATH (check: ffmpeg -version)

FIRST-TIME SETUP
  npm install
  npx playwright install chromium

LIVE PREVIEW (Chrome)
  npm run preview
  Open the printed URL. Use the scrub bar, Play/Pause, and the weather dropdown.
  Add ?weather=HEAVY_SNOW to the URL to start on a preset.

RENDER THE 5-SECOND MP4
  Windows:   render.bat
  Mac/Linux: ./render.sh
  Options:   --weather=NAME   (CLEAR_SPRING, ASH_VEIL [default], FREEZING_DRIZZLE,
                               HEAVY_SNOW, INTERIOR_HEARTH, SUN_RETURN)
             --gpu            (let Chromium use your GPU; default is software WebGL)
  Output:    out/preview_5s.mp4 (1920x1080, 30 fps, 150 frames, H.264 CRF 16)
  Example:   render.bat --weather=HEAVY_SNOW

DETERMINISM
  Every animation, particle, wind curve, camera move and grain pattern is a pure function
  of the frame index (window.setFrame(0..149)). Randomness uses a seeded PRNG (mulberry32).
  There is no Date.now() and no unseeded Math.random() in the render path.

NOTES
- The Keeper's long ground shadow is a sheared copy of the same 2D silhouette. A shadow map
  from a camera-facing billboard would be edge-on to a side sun and show only a sliver.
- Footstep dust and breath puffs come from precomputed gait events (heel strikes and exhale
  beats), so scrubbing back and forth reproduces the same puffs.
- Software WebGL renders slowly. Expect several minutes for the full 150 frames.

FILE MAP
  src/main.js            renderer, camera move, post pass, preview UI, window.setFrame
  src/worldState.js      shared deterministic state, wind, noise, PRNG
  src/sceneDiorama.js    terrain, granary, cottage, fence, wheat, ridge, pines, lights
  src/characterRig2D.js  2D inked puppet (pure pose function, canvas drawing, ground shadow)
  src/weatherEngine.js   weather presets, motes, footstep and breath puffs
  src/texturesProcedural.js  albedo, bump and roughness maps generated in code
  src/skyShader.js       GLSL sky dome with ash veil and off-axis sun
  scripts/render.js      headless Chromium + Vite + FFmpeg pipeline
