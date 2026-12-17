"""Reads and checks the timed script, and turns it into a first-draft shot list."""
import math
import re
from collections import Counter
from pathlib import Path

from . import roster


def monsters():
    return tuple(n.upper() for n in roster.monster_names())


def speakers():
    return ("WREN", "NARRATOR") + monsters()


SETS = ("street", "bedroom", "plate")
LINE = re.compile(r"^\s*([\d:.,]+)\s*(?:-->|-|–|—)\s*([\d:.,]+)\s*\|\s*([A-Za-z]+)\s*\|\s*(.+?)\s*$")


def seconds(stamp):
    total = 0.0
    for part in stamp.replace(",", ".").split(":"):
        total = total * 60 + float(part)
    return total


def parse(path):
    meta, lines, errors = {}, [], []
    for number, raw in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines(), 1):
        s = raw.strip()
        if not s:
            continue
        if s.startswith("#"):
            m = re.match(r"#\s*([a-z]+)\s*:\s*(.+)", s, re.I)
            if m:
                meta[m[1].lower()] = re.sub(r"\s{2,}\(.*$", "", m[2]).strip()      # "street   (street | bedroom)" -> "street"
            continue
        m = LINE.match(s)
        if not m:
            errors.append(f"script line {number}: cannot read {s!r}. Expected:  00:00.4 - 00:02.5 | WREN | Words")
            continue
        try:
            lines.append({"start": seconds(m[1]), "end": seconds(m[2]), "who": m[3].upper(), "text": m[4]})
        except ValueError:
            errors.append(f"script line {number}: bad timestamp in {s!r}")
    return meta, lines, errors


def validate(meta, lines, audio_seconds):
    errors = []
    if not lines:
        errors.append("the script has no timed lines")
    previous = 0.0
    for i, L in enumerate(lines, 1):
        if L["who"] not in speakers():
            errors.append(f"line {i}: unknown speaker {L['who']} (use {', '.join(speakers())})")
        if L["end"] - L["start"] < 0.2:
            errors.append(f"line {i}: must end at least 0.2 s after it starts")
        if L["start"] < previous - 0.05:
            errors.append(f"line {i}: overlaps the line before it")
        previous = max(previous, L["end"])
    used = sorted({L["who"] for L in lines if L["who"] in monsters()})
    if len(used) > 1:
        errors.append("one monster per video, but the script uses " + " and ".join(used))
    wanted = meta.get("monster", "").upper()
    if wanted and wanted not in monsters():
        errors.append(f"unknown monster '{wanted}' (use {', '.join(m.lower() for m in monsters())})")
    elif wanted and used and wanted != used[0]:
        errors.append(f"'# monster: {wanted.lower()}' does not match the speaker {used[0]}")
    place = meta.get("set", "street").lower()
    if place not in SETS:
        errors.append(f"unknown set '{place}' (use {', '.join(SETS)})")
    if place == "plate" and not meta.get("plate"):
        errors.append("set 'plate' needs a line such as  # plate: backdrop.png")
    if lines and audio_seconds < lines[-1]["end"] - 0.25:
        errors.append(f"the voiceover is {audio_seconds:.1f} s but the last line ends at {lines[-1]['end']:.1f} s")
    if audio_seconds > 180:
        errors.append("the voiceover is longer than 3 minutes")
    return errors


CYCLE = {"monster": ["monster_low", "monster_close", "ots_hero", "two"],
         "WREN": ["hero_close", "hero_medium", "two", "hero_close"],
         "NARRATOR": ["wide", "two", "high", "hero_medium"],
         None: ["hero_close", "hero_medium"]}


def direct(meta, lines, total):
    """A sensible first cut: change shot on every line, give pauses a reaction shot."""
    mons = monsters()
    cuts, previous_end = [], None
    for L in lines:
        begin = max(0.0, L["start"] - 0.12)
        if previous_end is None:
            cuts += [(0.0, "NARRATOR"), (begin, L["who"])] if begin > 1.0 else [(0.0, L["who"])]
        else:
            if begin - previous_end > 1.2:
                cuts.append((previous_end + 0.2, None))
            cuts.append((begin, L["who"]))
        previous_end = L["end"]
    if total - previous_end > 1.6:
        cuts.append((previous_end + 0.25, None))
    merged = [cuts[0]]
    for c in cuts[1:]:
        if c[0] - merged[-1][0] >= 0.7:
            merged.append(c)
    if len(merged) > 1 and total - merged[-1][0] < 0.7:
        merged.pop()
    segments = []
    for i, (a, who) in enumerate(merged):
        b = merged[i + 1][0] if i + 1 < len(merged) else total
        parts = max(1, math.ceil((b - a) / 4.0))
        segments += [(a + (b - a) * p / parts, a + (b - a) * (p + 1) / parts, who) for p in range(parts)]
    used, shots = Counter(), []
    for n, (a, b, who) in enumerate(segments):
        key = "monster" if who in mons else who
        cam = CYCLE[key][used[key] % len(CYCLE[key])]
        used[key] += 1
        for _ in range(len(CYCLE[key])):                  # a cut to the same framing looks like a mistake
            if not shots or cam != shots[-1]["camera"]:
                break
            cam = CYCLE[key][used[key] % len(CYCLE[key])]
            used[key] += 1
        if shots and cam == shots[-1]["camera"]:
            cam = "hero_medium" if cam != "hero_medium" else "two"
        beats = []

        def beat(actor, do, t=0.0, value=None):
            beats.append({"t": round(t, 2), "who": actor, "do": do, **({"value": value} if value else {})})

        if n == 0:
            beat("hero", "deadpan")
            if who in mons:
                beat("monster", "sleep")
                beat("monster", "wake", 0.2)
        if key == "monster":
            beat("hero", "look_monster")
            beat("monster", "lean_in", 0.15)
            beat("monster", "throw_up" if used[key] % 3 == 0 else "arms_rest", 0.3)
        elif who == "WREN":
            beat("monster", "lean_back")
            if cam in ("hero_close", "hero_medium"):
                beats += [{"t": 0.0, "who": "hero", "do": d} for d in ("head_reset", "look_camera", "deadpan")]
            else:
                beat("hero", "look_monster")
                beat("hero", "judging", 0.05)
        elif who == "NARRATOR":
            beat("hero", "head_reset")
            beat("hero", "neutral")
        else:
            beat("hero", "look_camera")
            beat("hero", "deadpan")
            beat("hero", "blink", 0.35)
            beat("hero", "eyes_right", 0.7)
        shots.append({"start": round(a, 3), "end": round(b, 3), "camera": cam,
                      "push": 1.12 if key == "monster" else 1.07, "beats": beats})
    punch = meta.get("punchline", "")
    last = next((L for L in reversed(lines) if L["who"] == "WREN"), None)
    if punch and punch.lower() not in ("none", "no", "off") and last:
        for shot in shots:
            if shot["start"] <= last["start"] < shot["end"]:
                at = max(0.0, last["start"] - shot["start"] - 0.1)
                shot["camera"] = "hero_medium"
                shot["beats"] += [{"t": round(at, 2), "who": "hero", "do": "headlamp_on"},
                                  {"t": round(at + 0.25, 2), "who": "hero", "do": "paddle", "value": punch},
                                  {"t": round(at + 0.9, 2), "who": "monster", "do": "slump"}]
                for later in shots[shots.index(shot) + 1:]:      # the paddle stays up: no tight close-ups after it
                    if later["camera"] == "hero_close":
                        later["camera"] = "hero_medium"
    return shots
