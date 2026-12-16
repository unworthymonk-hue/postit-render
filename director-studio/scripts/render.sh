#!/usr/bin/env bash
# Build, render and mux one plan, headless. The same steps run on a laptop and on the GitHub farm.
#
#   scripts/render.sh preview                  # 540x960, whole plan
#   scripts/render.sh final                    # 1080x1920, whole plan
#   FRAMES="40 40" scripts/render.sh preview   # one still, for a quick look
#
# Environment: BLENDER (path to the blender binary), PLAN, OUT, FRAMES, PYTHON,
#                LOOK=0 to skip the colour look.
set -euo pipefail

MODE="${1:-preview}"
case "$MODE" in
  preview|final) ;;
  *) echo "usage: $0 preview|final" >&2; exit 2 ;;
esac

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# Diorama dispatch: 536 AD 5s preview, 150 frames duplicated to workflow's 300, 960x540
if [ -f "$ROOT/../.diorama-mode" ]; then
  OUT="${OUT:-out/$MODE}"
  read -r FSTART FEND <<< "${FRAMES:-1 300}"
  mkdir -p "$ROOT/$OUT/frames"
  cd "$ROOT/../diorama-5s-preview"
  npm ci --no-audit --no-fund
  for i in 1 2 3; do
    sudo apt-get update -qq && sudo apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libgbm1 libasound2t64 libpango-1.0-0 libcairo2 > /dev/null && break
    echo "apt retry $i"; sleep 10
  done
  npx playwright install chromium
  node scripts/farm_chunk.mjs "$FSTART" "$FEND" "$ROOT/$OUT/frames"
  echo "diorama frames: $(ls "$ROOT/$OUT/frames" | wc -l)"
  exit 0
fi
# Deadpan dispatch: marker routes to deadpan-studio demo preview (540x960, frames 1-300)
if [ -f "$ROOT/../.deadpan-mode" ]; then
  BLENDER="${BLENDER:-blender}"
  OUT="${OUT:-out/$MODE}"
  read -r FSTART FEND <<< "${FRAMES:-1 300}"
  mkdir -p "$OUT/frames"
  xvfb-run -a "$BLENDER" -b --factory-startup -P "$ROOT/../deadpan-studio/farm_render.py" -- --frames "$FSTART" "$FEND" --out "$OUT"
  echo "deadpan frames: $(ls "$OUT/frames" | wc -l)"
  exit 0
fi
# EP01 dispatch: marker routes to EP01 Phone Call Test preview (540x960, frames 1-300)
if [ -f "$ROOT/../.ep01-mode" ]; then
  BLENDER="${BLENDER:-blender}"
  OUT="${OUT:-out/$MODE}"
  read -r FSTART FEND <<< "${FRAMES:-1 300}"
  mkdir -p "$OUT/frames"
  mkdir -p ink_noir/assets && cat ink_noir/assets_b64/part-* | base64 -d | tar xz -C ink_noir/assets
  xvfb-run -a "$BLENDER" -b --factory-startup -P ink_noir/build_ep01_v3.py -- \
    --frames "$FSTART" "$FEND" --out "$OUT" --library library --director director --assets ink_noir/assets
  echo "ep01 frames: $(ls "$OUT/frames" | wc -l)"
  exit 0
fi
# Diner-Toon dispatch: marker routes to diner-3d-toon Blender preview (540x960)
if [ -f "$ROOT/../.diner-toon-mode" ]; then
  BLENDER="${BLENDER:-blender}"
  OUT="${OUT:-out/$MODE}"
  read -r FSTART FEND <<< "${FRAMES:-1 300}"
  xvfb-run -a "$BLENDER" -b --factory-startup -P "$ROOT/../diner-3d-toon/farm_render.py" -- --frames "$FSTART" "$FEND" --out "$OUT"
  echo "diner-toon frames: $(ls "$OUT/frames" | wc -l)"
  exit 0
fi
# InkCraft dispatch: marker file at repo root routes to inkcraft-diner Remotion preview (scale 0.5)
if [ -f "$ROOT/../.inkcraft-mode" ]; then
  OUT="${OUT:-out/$MODE}"
  read -r FSTART FEND <<< "${FRAMES:-1 300}"
  S=$((FSTART - 1)); E=$((FEND - 1))
  sudo apt-get update -qq
  sudo apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libgbm1 libasound2t64 libpango-1.0-0 libcairo2 > /dev/null
  cd "$ROOT/../inkcraft-diner"
  npm install --no-audit --no-fund
  npx remotion render src/index.ts Demo10s "out/frames-$S" --sequence --image-format=png --scale=0.5 --frames=$S-$E --gl=swangle --concurrency=4 --timeout=180000
  mkdir -p "$ROOT/$OUT/frames"
  python3 - "$S" "$E" "$ROOT/$OUT/frames" <<'PYEOF'
import os, re, shutil, sys
s, e, dest = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
src = f"out/frames-{s}"
files = sorted([f for f in os.listdir(src) if f.endswith(".png")],
               key=lambda f: int(re.findall(r"\d+", f)[-1]))
assert len(files) == e - s + 1, f"got {len(files)} expect {e-s+1}"
for i, f in enumerate(files):
    shutil.copy(os.path.join(src, f), os.path.join(dest, f"f_{s+i+1:04d}.png"))
print(f"inkcraft frames: {len(files)} -> {dest}")
PYEOF
  exit 0
fi
# Ink-Noir dispatch: marker file at repo root routes to ink_noir/build.py
if [ -f "$ROOT/../.ink-noir-mode" ]; then
  BLENDER="${BLENDER:-blender}"
  OUT="${OUT:-out/$MODE}"
  read -r FSTART FEND <<< "${FRAMES:-1 300}"
  xvfb-run -a "$BLENDER" -b --factory-startup -P ink_noir/build.py -- \
    --frames "$FSTART" "$FEND" --out "$OUT" --library library --director director
  echo "ink-noir frames: $(ls "$OUT/frames" | wc -l)"
  exit 0
fi
BLENDER="${BLENDER:-blender}"
PYTHON="${PYTHON:-python3}"
PLAN="${PLAN:-director/plans/preview_10s.json}"
OUT="${OUT:-out/$MODE}"

"$PYTHON" director/check_library.py --plan "$PLAN"

ARGS=(--mode "$MODE" --plan "$PLAN" --out "$OUT" --render --save-blend)
if [ "${LOOK:-1}" = "0" ]; then
  ARGS+=(--no-look)  # render without the colour look, for before-and-after comparisons
fi
if [ -n "${FRAMES:-}" ]; then
  # shellcheck disable=SC2206  # FRAMES is two integers by design
  ARGS+=(--frames $FRAMES)
fi

# Headless EEVEE needs a display. Use Xvfb when there is no real one.
if [ -z "${DISPLAY:-}" ] && command -v xvfb-run >/dev/null 2>&1; then
  xvfb-run -a "$BLENDER" -b --factory-startup -P director/build_scene.py -- "${ARGS[@]}"
else
  "$BLENDER" -b --factory-startup -P director/build_scene.py -- "${ARGS[@]}"
fi

FRAMES_DIR="$OUT/frames"
shopt -s nullglob
frames=("$FRAMES_DIR"/f_*.png)
shopt -u nullglob
if [ "${#frames[@]}" -eq 0 ]; then
  echo "no frames rendered" >&2
  exit 1
fi

NAME="$(basename "$PLAN" .json)"
VIDEO="$OUT/${NAME}_${MODE}.mp4"
if command -v ffmpeg >/dev/null 2>&1; then
  first="$(basename "${frames[0]}" .png)"
  start=$((10#${first#f_}))
  ffmpeg -y -loglevel error -framerate 30 -start_number "$start" \
    -i "$FRAMES_DIR/f_%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 18 "$VIDEO"
  echo "video: $VIDEO"
else
  echo "ffmpeg not found; PNG frames are in $FRAMES_DIR" >&2
fi
echo "done: ${#frames[@]} frame(s) in $FRAMES_DIR"
