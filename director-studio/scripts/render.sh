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
