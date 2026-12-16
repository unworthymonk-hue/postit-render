536 AD   /   THE KEEPER
Three.js • WebGL 2 • 30 fps • 1920 × 1080 local export

OPEN THE PROJECT
Unzip into a writable folder. Install Node.js 22.12+ or 24 LTS. In the
folder containing package.json, run

    npm install
    npm run preview

Use current desktop Chrome or Edge with WebGL 2 and float render targets.
The viewer opens on the creek in spring. Choose "Iron bolt in darkness"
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

The video runs for 600 seconds. A longer WAV is cut to length and a short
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

RENDER ON YOUR COMPUTER
    npm run render -- --start 1650 --end 1800
    npm run render -- --act 3
    npm run render -- --act 4 --weather=HEAVY_SNOW
    npm run render

The first example exports five seconds. Start is inclusive, end exclusive.
Both are absolute frame numbers even when --act is specified. The last
command runs the full project. Windows render.bat and macOS/Linux
./render.sh accept the same flags, for example ./render.sh --act 1.
Use sh render.sh if the unzip utility removed the executable bit.

The first installation and Playwright Chromium download require internet.
Vite binds to loopback. Playwright feeds PNGs directly into FFmpeg.
Each successful run replaces out/final_render.mp4 (H.264, CRF 16,
yuv420p, 30 fps, optional AAC). Rename previous results to keep them.
The renderer retries WebGL failures with SwiftShader. Use --software to
start there. CPU rendering can take many hours. For a custom FFmpeg with
libx264, set FFMPEG_PATH to the executable path. On Linux, use Playwright's
documented Chromium OS dependencies if browser libraries are missing.

FOLEY AND QA
    npm run markers
    npm run markers -- --act 5
    npm run check
    npm run build
    npx playwright install chromium
    npm run webgl

Markers and render both replace out/foley_markers.json for the selected
range. frame and seconds are master positions. clipFrame and clipSeconds
are relative to the selection. Heel strikes, door impacts and gust peaks
are cues for sound design. They do not generate an effects soundtrack.

check exercises timing, stance coordinates, replay, cue and range logic.
build checks browser bundling. webgl uses software Chromium to sample
each shot midpoint, test weather overrides and compare a repeated frame
at 480 × 270. It creates no video. CHROMIUM_PATH may point this test at an
installed Chromium binary. The checks sample shots and cannot detect every
visual defect or guarantee performance on another graphics driver.

EDIT MAP • src/timeline.json
Act 1      0–1649       00:00   The key
Act 2   1650–5249       00:55   The ash veil
Act 3   5250–9149       02:55   The first calculation
Act 4   9150–12749      05:05   The turn
Act 5  12750–15899      07:05   The other side of the door
Act 6  15900–17999      08:50   The cost of the sun

Keep shots contiguous with exclusive ends. Use even starts and even
strideFrames for poses on twos. Set steps for walking shots. impacts and
face.stress use absolute frames. gust peaks 36 frames into the shot.
Set angle to front, threeQuarter, profile, back, or auto with heading in
radians. Face controls include browHeight, browTilt, eyelidWeight, gaze
and smile. State names are idleBreathe, walkCycle, carryBuckets,
buckleKnees, digGrave, swingSpade, kneel, handOverKey, shiver and lookUp.

camera.coverage accepts wide, twoShot, shoulder, face, insert or tilt.
mm is the base lens, zoom the final focal multiplier, arc the sideways
dolly factor. Flags are pull, locked, wipe and rack. An optional camera.path
object takes eye and target arrays of [x,y,z] spline knots in meters.
Y is up. The default camera looks toward negative Z.

weatherPreset and --weather accept CLEAR_SPRING, ASH_VEIL,
FREEZING_DRIZZLE, HEAVY_SNOW, INTERIOR_HEARTH and SUN_RETURN.
AUTO follows the cut. The live override changes weather on the current
set. It does not relocate the actors or swap sets.

For scripting, wait for window.ready and call window.setFrame(i) with
0 <= i < window.TOTAL_FRAMES. window.FPS is 30. Use ?capture=1 to
hide controls, set 1080p and check the WebGL commit on every call.
