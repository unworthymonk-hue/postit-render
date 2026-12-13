#!/usr/bin/env bash
set -euo pipefail

RES="${1:-1080p}"
ASPECT="${2:-9:16}"
OUT_FILE="out/midnight_diner_demo_${RES}_${ASPECT//:/x}.mp4"

echo "Rendering ToonCraft 3D-EEVEE Demo ($RES, $ASPECT) -> $OUT_FILE"
blender --background --python build_demo_10s.py -- --render --res "$RES" --aspect "$ASPECT" --out "$OUT_FILE"
