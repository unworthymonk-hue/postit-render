#!/usr/bin/env python3
"""Check a timed script, convert an SRT, or check a monster spec. No Blender needed.

  python scripts/check_script.py script.txt --seconds 42.5
  python scripts/check_script.py --from-srt voice.srt --default NARRATOR --set street --monster shade --punchline 2/10 > script.txt
  python scripts/check_script.py --check-monster moss
"""
import argparse
import re
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studio import roster, script_io  # noqa: E402


def stamp(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def from_srt(path, default, title, set_, monster, punchline):
    text = Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    out = [f"# title: {title}", f"# set: {set_}", f"# monster: {monster}", f"# punchline: {punchline}", ""]
    known = script_io.speakers()
    for block in re.split(r"\n\s*\n", text.strip()):
        rows = [r for r in block.split("\n") if r.strip()]
        at = next((i for i, r in enumerate(rows) if "-->" in r), None)
        if at is None:
            continue
        a, b = (script_io.seconds(x.split()[0]) for x in rows[at].split("-->"))
        words, who = " ".join(rows[at + 1:]).strip(), default.upper()
        m = re.match(r"([A-Za-z]+)\s*:\s*(.+)", words)
        if m and m.group(1).upper() in known:
            who, words = m.group(1).upper(), m.group(2)
        out.append(f"{stamp(a)} - {stamp(b)} | {who:<8} | {words}")
    return "\n".join(out) + "\n"


def wav_seconds(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def check(path, seconds):
    meta, lines, errors = script_io.parse(path)
    errors += script_io.validate(meta, lines, seconds if seconds else (lines[-1]["end"] + 0.5 if lines else 0))
    warnings = []
    if lines:
        if lines[0]["start"] > 1.5:
            warnings.append(f"the first words start at {lines[0]['start']:.1f} s; open with a hook in the first 1.5 s")
        if lines[-1]["end"] > 75:
            warnings.append("longer than 75 s is long for a short")
        for i, L in enumerate(lines, 1):
            if len(L["text"].replace("*", "").split()) > 14:
                warnings.append(f"line {i} has more than 14 words; split it")
            if L["who"] != "NARRATOR" and "*" not in L["text"]:
                warnings.append(f"line {i} has no *red keyword*")
    print(f"\n  {len(lines)} lines | set {meta.get('set', 'street')} | monster {meta.get('monster', 'from the speakers')} | "
          f"punchline {meta.get('punchline', 'none')}")
    if errors:
        print("\n  Fix these first:")
        for e in errors:
            print("   x " + e)
        return 1
    duration = max(seconds or 0, lines[-1]["end"] + 0.4)
    print(f"  duration {duration:.1f} s. First-draft shot plan (the studio makes the same one):")
    for i, s in enumerate(script_io.direct(meta, lines, duration), 1):
        print(f"   shot {i:2d}  {s['start']:6.2f} - {s['end']:6.2f}  {s['camera']}")
    for w in warnings:
        print("   ! " + w)
    print("\n  Script is valid.\n")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?")
    ap.add_argument("--seconds", type=float, help="length of the voiceover in seconds")
    ap.add_argument("--audio", help="a .wav voiceover (its length is read for you)")
    ap.add_argument("--from-srt")
    ap.add_argument("--default", default="NARRATOR", help="speaker for SRT lines with no 'NAME:' prefix")
    ap.add_argument("--title", default="Episode")
    ap.add_argument("--set", default="street")
    ap.add_argument("--monster", default="vendor")
    ap.add_argument("--punchline", default="none")
    ap.add_argument("--check-monster")
    a = ap.parse_args()
    if a.check_monster:
        try:
            spec = roster.spec_for(a.check_monster)
        except ValueError as e:
            print("  x " + str(e))
            return 1
        print(f"  monster '{a.check_monster}' is valid: {spec['eyes']} eye(s), {spec['crown']}, scale {spec['scale']}")
        return 0
    if a.from_srt:
        sys.stdout.write(from_srt(a.from_srt, a.default, a.title, a.set, a.monster, a.punchline))
        return 0
    if not a.script:
        ap.print_help()
        return 1
    seconds = a.seconds or (wav_seconds(a.audio) if a.audio else None)
    return check(a.script, seconds)


if __name__ == "__main__":
    sys.exit(main())
