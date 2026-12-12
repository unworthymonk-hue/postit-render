#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
MODE="${1:---preview}"
if [ "$MODE" = "--ref-sheets" ]; then
    python3 render_local.py --ref-sheets
else
    python3 render_local.py "$MODE" --burn-captions
fi
