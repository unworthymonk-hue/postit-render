"""Check the library layout and the plan's assets. Pure Python, no Blender needed.

    python director/check_library.py
    python director/check_library.py --plan director/plans/preview_10s.json
Exit code 0 means the library is ready for the farm render.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import asset_finder  # noqa: E402
import config  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--plan", default=str(config.PLANS_DIR / "preview_10s.json"))
    p.add_argument("--library", default=str(config.LIBRARY_DIR))
    args = p.parse_args()
    assets = asset_finder.find_assets(Path(args.library))
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    for line in asset_finder.describe(assets):
        print(line)
    problems = asset_finder.validate_plan(assets, plan)
    if problems:
        print(f"\nNOT READY for plan '{plan.get('name')}':")
        for line in problems:
            print("  - " + line)
        return 1
    print(f"\nREADY: plan '{plan.get('name')}' has every asset it needs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
