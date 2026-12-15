"""Entry point: blender -b --factory-startup -P run.py -- COMMAND ..."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import pipeline  # noqa: E402

pipeline.main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
