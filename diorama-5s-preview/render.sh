#!/usr/bin/env bash
# Mac/Linux one-command render. Usage: ./render.sh [--weather=HEAVY_SNOW] [--gpu]
set -e
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null 2>&1 || { echo "FFmpeg not found on PATH. Install it (brew install ffmpeg / apt install ffmpeg) and retry."; exit 1; }
[ -d node_modules ] || npm install
npx playwright install chromium
npm run render -- "$@"
