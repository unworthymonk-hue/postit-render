#!/usr/bin/env bash
# Usage: ./render.sh --preview | --final   (extra flags such as --burn-captions are passed through)
cd "$(dirname "$0")"
python3 render_local.py "${@:---preview}"
