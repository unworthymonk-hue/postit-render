"""The monster roster. No Blender needed here, so scripts and specs can be checked anywhere."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DEFAULT = dict(skin="#2B2242", claw="#DAD3EA", glow="#F7F2A6", light="#B58CFF", rim=1.7, scale=1.0,
               torso=[0.2, 0.15, 0.42], head=[0.24, 0.2, 0.2], legs=0.45, arm=[0.40, 0.38, 0.034],
               eyes=2, eye_size=1.0, pupil="slit", crown="horns", teeth=0.024)

PRESETS = {
    "shade": {},
    "bogle": dict(skin="#3F6B4B", claw="#F2E8C9", glow="#FFE45C", light="#9CE6A8", scale=0.85,
                  torso=[0.2, 0.17, 0.3], head=[0.31, 0.25, 0.27], legs=0.2, arm=[0.5, 0.46, 0.042],
                  eyes=3, eye_size=1.05, pupil="round", crown="ears", teeth=0.02),
    "lurker": dict(skin="#40324F", claw="#E7DDF5", glow="#FF7A59", light="#FF9A7A",
                   torso=[0.17, 0.13, 0.6], head=[0.2, 0.18, 0.19], legs=0.7, arm=[0.6, 0.55, 0.03],
                   eyes=1, pupil="round", crown="antennae", teeth=0.03),
}

RANGES = {"scale": (0.6, 1.6), "rim": (0.0, 3.0), "legs": (0.15, 0.9), "eyes": (1, 3),
          "eye_size": (0.6, 1.8), "teeth": (0.0, 0.05)}
CHOICES = {"pupil": ("slit", "round"), "crown": ("horns", "antennae", "ears", "none")}
TRIPLES = {"torso": ((0.08, 0.8), "half-sizes x, y, z in metres"),
           "head": ((0.1, 0.5), "half-sizes x, y, z in metres"),
           "arm": ((0.015, 0.9), "upper arm length, forearm length, arm radius")}


def monster_names():
    custom = sorted(p.stem.lower() for p in (ROOT / "monsters").glob("*.json") if not p.stem.startswith("_"))
    return ["vendor"] + list(PRESETS) + [n for n in custom if n not in PRESETS and n != "vendor"]


def spec_for(name):
    """The checked spec for a creature (not the vendor, which is hand built)."""
    name = name.lower()
    if name in PRESETS:
        raw = PRESETS[name]
    else:
        path = ROOT / "monsters" / f"{name}.json"
        if not path.exists():
            raise ValueError(f"unknown monster '{name}'. Choose from: {', '.join(monster_names())}, "
                             f"or add monsters/{name}.json (see guides/extending.md)")
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise ValueError(f"monsters/{name}.json is not valid JSON: {e}")
    unknown = sorted(set(raw) - set(DEFAULT))
    if unknown:
        raise ValueError(f"monsters/{name}.json: unknown field(s) {', '.join(unknown)}. Allowed: {', '.join(DEFAULT)}")
    spec = {**DEFAULT, **raw}
    errors = []
    for key in ("skin", "claw", "glow", "light"):
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(spec[key])):
            errors.append(f"{key} must be a color like #2B2242")
    for key, (lo, hi) in RANGES.items():
        if not isinstance(spec[key], (int, float)) or not lo <= spec[key] <= hi:
            errors.append(f"{key} must be a number from {lo} to {hi}")
    for key, options in CHOICES.items():
        if spec[key] not in options:
            errors.append(f"{key} must be one of {', '.join(options)}")
    for key, ((lo, hi), meaning) in TRIPLES.items():
        v = spec[key]
        if not (isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) and lo <= x <= hi for x in v)):
            errors.append(f"{key} must be 3 numbers from {lo} to {hi} ({meaning})")
    if errors:
        raise ValueError(f"monster '{name}': " + "; ".join(errors))
    spec["eyes"] = int(spec["eyes"])
    return spec
