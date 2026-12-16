#!/bin/sh
# Usage: sh studio.sh demo   |   sh studio.sh new myvideo script.txt voice.wav   (see README.md)
cd "$(dirname "$0")" || exit 1
B="${BLENDER:-}"
[ -z "$B" ] && [ -x "/Applications/Blender.app/Contents/MacOS/Blender" ] && B="/Applications/Blender.app/Contents/MacOS/Blender"
[ -z "$B" ] && B="$(command -v blender)"
if [ -z "$B" ]; then
  echo "Blender was not found. Install it free from https://www.blender.org/download/ (4.5 LTS or newer),"
  echo "or set BLENDER=/path/to/blender and run again."
  exit 1
fi
exec "$B" -b --factory-startup --python-exit-code 1 -P run.py -- "$@"
