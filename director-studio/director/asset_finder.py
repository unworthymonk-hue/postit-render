"""Find library files by keyword, anywhere under each drop folder.

Pure Python: check_library.py and the tests run without Blender. Files are matched
on their relative path, so Mixamo's default names, Poly Haven slugs and hand-renamed
files all work and nothing needs renaming.
"""
from __future__ import annotations
import re
from pathlib import Path

import config

CHARACTER_EXT = {".glb", ".fbx"}
ANIM_EXT = {".fbx"}
HDRI_EXT = {".hdr", ".exr"}
TEXTURE_EXT = {".jpg", ".jpeg", ".png", ".exr", ".webp"}

MONSTER_WORDS = ("monster", "zombie", "mutant", "creature", "beast", "ghoul")

# clip key -> ordered (must-contain-all, must-not-contain) rules. Matching is on the
# name with spaces and punctuation removed, so "Fast Run", "fast_run" and "FastRun" all hit.
CLIP_RULES = {
    "fast_run": [(["fast", "run"], []), (["sprint"], []),
                 (["run"], ["zombie", "mutant", "monster"])],
    "zombie_run": [(["zombie", "run"], []), (["mutant", "run"], []), (["monster", "run"], [])],
    "terrified": [(["terrif"], []), (["scared"], []), (["afraid"], [])],
    "texting": [(["text"], []), (["phone"], [])],
    "sitting_idle": [(["sit", "idle"], []), (["sitting"], []), (["sit"], [])],
}

CLIP_LABELS = {
    "fast_run": "Fast Run",
    "zombie_run": "Zombie Running",
    "terrified": "Terrified",
    "texting": "Texting While Standing",
    "sitting_idle": "Sitting Idle",
}

HDRI_RULES = {
    "night": ["night", "moonless", "bund", "midnight", "dark"],
    "sunset": ["sunset", "dusk", "golden", "sunrise"],
    "interior": ["studio", "interior", "room", "indoor"],
}

# Poly Haven PBR files use diff / nor_gl / rough tokens; these are the role words.
TEXTURE_ROLE_TOKENS = {
    "color": {"diff", "diffuse", "color", "colour", "albedo", "basecolor", "col"},
    "normal": {"nor", "normal"},
    "roughness": {"rough", "roughness"},
}
TEXTURE_IGNORE_TOKENS = {"gl", "dx", "arm", "jpg", "png", "exr", "webp"}
TEXTURE_KINDS = ("concrete", "asphalt")


def _compact(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return path.name


def _files(folder: Path, exts: set[str]) -> list[Path]:
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in exts)


def match_clip(name: str) -> str | None:
    """Clip key for a file name, or None when nothing matches."""
    c = _compact(name)
    for key, rules in CLIP_RULES.items():
        for includes, excludes in rules:
            if all(tok in c for tok in includes) and not any(ex in c for ex in excludes):
                return key
    return None


def match_hdri(name: str) -> str:
    c = _compact(name)
    for mood, words in HDRI_RULES.items():
        if any(w in c for w in words):
            return mood
    return "other"


def find_characters(folder: Path) -> dict:
    files = _files(folder, CHARACTER_EXT)
    is_monster = lambda p: any(w in _compact(_rel(p, folder)) for w in MONSTER_WORDS)
    monsters = [p for p in files if is_monster(p)]
    heroes = [p for p in files if "hero" in _compact(_rel(p, folder))]
    hero = heroes[0] if heroes else next((p for p in files if not is_monster(p)), None)
    monster = next((p for p in monsters if p != hero), None)
    if monster is None:
        monster = next((p for p in files if p != hero), None)
    return {"hero": hero, "monster": monster, "all": files}


def find_clips(folder: Path) -> dict:
    clips: dict[str, list[Path]] = {}
    unmatched: list[str] = []
    for p in _files(folder, ANIM_EXT):
        key = match_clip(_rel(p, folder))
        if key is None:
            unmatched.append(_rel(p, folder))
        else:
            clips.setdefault(key, []).append(p)
    chosen = {}
    duplicates = {}
    for key, paths in clips.items():
        paths.sort(key=lambda p: (len(p.name), p.name))  # shortest, most generic name wins
        chosen[key] = paths[0]
        if len(paths) > 1:
            duplicates[key] = [_rel(p, folder) for p in paths[1:]]
    return {"clips": chosen, "unmatched": unmatched, "duplicates": duplicates}


def find_hdris(folder: Path) -> dict:
    moods: dict[str, list[Path]] = {"night": [], "sunset": [], "interior": [], "other": []}
    for p in _files(folder, HDRI_EXT):
        moods[match_hdri(_rel(p, folder))].append(p)
    return moods


def pick_hdri(hdris: dict, mood: str) -> Path | None:
    """Best HDRI for a mood, else any HDRI, else None."""
    if hdris.get(mood):
        return hdris[mood][0]
    for paths in hdris.values():
        if paths:
            return paths[0]
    return None


def _texture_role(token_set: set[str]) -> str | None:
    for role, words in TEXTURE_ROLE_TOKENS.items():
        if token_set & words:
            return role
    return None


def find_texture_sets(folder: Path) -> dict:
    """Group PBR maps by material set. Returns {set_name: {kind, color, normal, roughness}}."""
    sets: dict[str, dict] = {}
    for p in _files(folder, TEXTURE_EXT):
        tokens = [t for t in re.split(r"[^a-z0-9]+", p.stem.lower()) if t]
        role = _texture_role(set(tokens))
        if role is None:
            continue
        base = [t for t in tokens
                if t not in TEXTURE_IGNORE_TOKENS
                and not re.fullmatch(r"\d+k", t)
                and t not in {w for ws in TEXTURE_ROLE_TOKENS.values() for w in ws}]
        name = "_".join(base) or p.stem.lower()
        entry = sets.setdefault(name, {"kind": next((k for k in TEXTURE_KINDS if k in name), "other")})
        entry.setdefault(role, p)
    return sets


def pick_texture_set(sets: dict, kind: str) -> tuple[str, dict] | None:
    """Complete set (colour, normal and roughness) for a kind, else any complete set."""
    def complete(s):
        return all(k in s for k in ("color", "normal", "roughness"))
    for name, s in sets.items():
        if s.get("kind") == kind and complete(s):
            return name, s
    for name, s in sets.items():
        if complete(s):
            return name, s
    return None


def find_assets(root: Path | None = None) -> dict:
    root = Path(root) if root else config.LIBRARY_DIR
    chars = find_characters(root / "characters")
    clips = find_clips(root / "animations")
    return {
        "root": root,
        "characters": chars,
        "clips": clips["clips"],
        "clip_unmatched": clips["unmatched"],
        "clip_duplicates": clips["duplicates"],
        "hdris": find_hdris(root / "hdri"),
        "textures": find_texture_sets(root / "textures"),
    }


def validate_plan(assets: dict, plan: dict) -> list[str]:
    """Human-readable list of everything the plan needs that the library lacks. Empty = ready."""
    problems = []
    used_roles, used_clips, used_kinds = set(), set(), set()
    for shot in plan["shots"]:
        for role in ("hero", "monster"):
            if shot.get(role):
                used_roles.add(role)
                for seg in shot[role]:
                    used_clips.add(seg["clip"])
        used_kinds.add(shot.get("floor", "concrete"))
        if shot.get("sky") and shot["sky"] not in HDRI_RULES:
            problems.append(f"{shot['id']}: unknown sky '{shot['sky']}' (use night, sunset or interior)")
    import light_preset_data
    known_lights = set(config.LIGHT_PALETTES) | set(light_preset_data.PRESETS)
    for shot in plan["shots"]:
        if shot.get("lights") not in known_lights:
            problems.append(f"{shot['id']}: unknown lights '{shot.get('lights')}' "
                            f"(use one of: {', '.join(sorted(known_lights))})")
    for clip in sorted(used_clips):
        if clip not in CLIP_RULES:
            problems.append(f"plan uses unknown clip '{clip}'")
        elif clip not in assets["clips"]:
            problems.append(f"missing animation for '{clip}': download Mixamo '{CLIP_LABELS[clip]}' "
                            "(FBX, Without Skin, 30 fps) into library/animations/")
    chars = assets["characters"]
    if "hero" in used_roles and chars["hero"] is None:
        problems.append("missing hero: put one .glb or .fbx Mixamo character in library/characters/")
    if "monster" in used_roles and chars["monster"] is None:
        problems.append("missing monster: add a second Mixamo character with 'monster', 'zombie' or "
                        "'mutant' in its file name to library/characters/")
    if not any(assets["hdris"].values()):
        problems.append("missing HDRI: put at least one Poly Haven .hdr in library/hdri/")
    for kind in sorted(used_kinds):
        if pick_texture_set(assets["textures"], kind) is None:
            problems.append(f"missing PBR set for '{kind}': need colour, normal and roughness maps "
                            f"(e.g. *_diff_2k.jpg, *_nor_gl_2k.jpg, *_rough_2k.jpg) in library/textures/")
    return problems


def describe(assets: dict) -> list[str]:
    lines = [f"Library root: {assets['root']}"]
    c = assets["characters"]
    lines.append(f"  hero    : {c['hero'].name if c['hero'] else 'NOT FOUND'}")
    lines.append(f"  monster : {c['monster'].name if c['monster'] else 'NOT FOUND'}")
    for key in CLIP_RULES:
        p = assets["clips"].get(key)
        lines.append(f"  clip {key:<13}: {p.name if p else 'NOT FOUND'}")
    for dup_key, names in assets["clip_duplicates"].items():
        lines.append(f"  note: extra files for {dup_key} ignored: {', '.join(names)}")
    for name in assets["clip_unmatched"]:
        lines.append(f"  note: unmatched animation ignored: {name}")
    for mood, paths in assets["hdris"].items():
        for p in paths:
            lines.append(f"  hdri {mood:<9}: {p.name}")
    if not any(assets["hdris"].values()):
        lines.append("  hdri    : NOT FOUND")
    for name, s in assets["textures"].items():
        have = ",".join(k for k in ("color", "normal", "roughness") if k in s)
        lines.append(f"  texture {name} ({s.get('kind')}): {have}")
    if not assets["textures"]:
        lines.append("  texture : NOT FOUND")
    return lines
