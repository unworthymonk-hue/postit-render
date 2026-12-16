536 AD   /   THE KEEPER     •     PHASE A
Three.js • WebGL 2 • 30 fps • 1920 × 1080 local export

OPEN THE PROJECT
Unzip into a writable folder. Install Node.js 22.12+ or 24 LTS. In the
folder containing package.json, run

    npm install
    npm run stress

MUTE TEST   /   12 SECONDS
Press Play. This 960 × 540 review cut samples three original shots.
  0–119     S50   Read the loaf, lock and sacks without color cues.
120–239     S48   Watch the gaze and snow against the still camera.
240–359     S84   Watch the doorway clear to reveal the stores.
Open qc/index.html directly for paired PNGs, checks and shot data.
The full interactive timeline is available with

    npm run preview

Use current desktop Chrome or Edge with WebGL 2 and float render targets.
The full viewer opens on the creek in spring. Choose "Iron bolt in darkness"
or scrub to 0 to start at the beginning. The opening fades up from black.
The preview canvas is 1280 × 720. Select a shot or weather override and
use Play, Pause and the frame slider. Follow timeline restores the edit.
The inspector reports lens, focus distance, weather, sound, mouth cues,
key angle and time. Append ?frame=16095 to the preview URL for the handoff.

EDIT AND SOUND
The cut follows the production script v3.0 chapter clock. It is an editable
10-minute animatic with 96 shots. Shot boundaries and dialogue windows
within each chapter are estimates. No final recording or mouth data was
available for alignment. Props, crowd movement and background action are
stylized. Some story beats are conveyed by inserts or reaction shots.

Place the following optional files here BEFORE starting Vite or rendering.
Restart the server when adding, replacing or removing a file.

    public/vo_master.wav     One PCM WAV beginning at frame 0
    public/rhubarb.json      Rhubarb mouthCues for the same track

The provisional cut runs for 600 seconds. A longer WAV is cut to length and a short
one is padded with silence. Without a WAV the video is silent. With a WAV
the preview follows its clock and can skip frames on slow devices. The
export always steps one frame at a time. No images or artwork are needed.

Use master-track seconds, including any opening silence. Example JSON
    {"mouthCues":[{"start":101.0,"end":101.12,"value":"D"}]}
Only the lead in shots marked dialogue speaks. Gaps rest at X. With no
cues, demo mouth cycles indicate dialogue. Replace them with actual cues
and adjust the edit to the final voice before a production render.
An installed Rhubarb CLI can create this file locally with
    rhubarb -f json -o public/rhubarb.json public/vo_master.wav

RENDER ON YOUR COMPUTER ONLY
    npm run render -- --stress
    npm run render -- --start 1650 --end 1800
    npm run render -- --act 3
    npm run render -- --act 4 --weather=HEAVY_SNOW
    npm run render

The standalone --stress flag exports a silent out/stress_12s.mp4.
The 1650–1800 range exports five seconds. Start is inclusive, end exclusive.
Both are absolute frame numbers even when --act is specified. The last
command runs the full project. Windows render.bat and macOS/Linux
./render.sh accept the same flags, for example ./render.sh --act 1.
Use sh render.sh if the unzip utility removed the executable bit.

The first installation and Playwright Chromium download require internet.
Vite binds to loopback. Playwright feeds PNGs directly into FFmpeg.
Each successful regular export replaces out/final_render.mp4 (H.264, CRF 16,
yuv420p, 30 fps, optional AAC). Rename previous results to keep them.
The renderer retries WebGL failures with SwiftShader. Use --software to
start there. CPU rendering can take many hours. For a custom FFmpeg with
libx264, set FFMPEG_PATH to the executable path. On Linux, use Playwright's
documented Chromium OS dependencies if browser libraries are missing.

LOCKED EDIT
The Gothic production rules take precedence. Cameras stay locked unless
a beat specifies a move. Weather, fabric, breath and acting continue.
The default transition is a hard cut. A moving door plays inside its shot.

src/bible.json holds designs, layouts, continuity, gear and scene climate.
src/timeline.json contains 96 ordered screenplay beats with source anchors,
intent, framing and relative timing. src/edit.js compiles frame ranges.
tests/locks.json fingerprints both authored inputs. Use timing overrides
for editorial changes and keep the approved design and cut files intact.

PHASE B   /   PENDING
The WAV and mouth data do not define the edit points. After aligning the
recording, supply a JSON array of 96 consecutive end marks in master
seconds. The first entry might be {"id":"S01","endSeconds":3.0}.
Optional stress arrays use seconds relative to that beat's start.

    npm run retime -- path-to-marks.json

This writes src/timing.json after validation. Cuts round to even frames.
Additional time changes the hold. The compiler protects action timing,
stride cadence and a minimum 14-frame landing. Keep the three excerpt
shots at least four seconds long for stress mode. Restart the viewer
and rerun QC after changes. Restore {} in src/timing.json to reset.
Use npm run markers to refresh out/foley_markers.json.

VERIFICATION   /   NO VIDEO REQUIRED
    npx playwright install chromium
    npm run qc
    npm run webgl

QC rebuilds the review package. It runs baseline (syntax, timing, plants,
cloth, visemes, ledger, build, Foley), geometry (every frame), visual
(shot midpoint mattes and six presets), stress:check, strips and report.
webgl independently exercises the browser controls and checks replay.
The archive contains combined PNG strips and per-shot measurements.
Individual PNGs are regenerated by visual and stress:check before strips.
Save a copy of the delivered qc folder before rerunning. Thresholds and
coverage are explained in qc/index.html. Review S82 and S80 in grayscale
first because their local contrast scores sit closest to the floor.
The measurements cannot replace a viewer's judgment of expression,
occlusion or timing. No production video or recordings are included.
