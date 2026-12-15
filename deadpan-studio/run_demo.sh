#!/bin/sh
cd "$(dirname "$0")" || exit 1
sh ./studio.sh demo && echo "Done. Open the folder projects/demo (preview.html and demo_10s.mp4)."
