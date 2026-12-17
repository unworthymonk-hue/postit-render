# Writing an episode

## Shape (25 to 60 seconds)
1. Hook, 0-2 s: the monster (or the narrator) says the scary line immediately.
2. Threat: one or two lines that escalate.
3. Deadpan: a silent reaction shot of Wren, then one dry line.
4. Escalation: the monster gets more upset (caps, `?!`).
5. Punchline: Wren's last line, with the score paddle (`# punchline: 2/10`).

## Line rules
* At most 12 words per line, 1 to 3 seconds each. Speakers: `WREN`, `NARRATOR` (voice only), and one monster.
* One `*red keyword*` per spoken line (not needed for the narrator). Captions break into chunks of at most 4 words by themselves.
* Leave 0.3 to 0.6 s between lines. A gap of 1.2 s or more becomes a reaction shot: use it for Wren's silent stare.
* No gore, no real people, no brands or franchise characters. Monsters are new designs.

## Timestamps
The voiceover decides the times. Get them from your voice tool or a caption tool as an SRT, then convert:

    python scripts/check_script.py --from-srt voice.srt --default NARRATOR --set street --monster shade --punchline 2/10 > script.txt

Start an SRT line with `WREN:` or the monster's name to set the speaker. Then check it (no Blender needed):

    python scripts/check_script.py script.txt --seconds 42.5

## Script file

    # title: Closet test
    # set: bedroom              (street | bedroom | plate)
    # monster: shade            (vendor | shade | bogle | lurker | your own spec)
    # punchline: 3/10           (none to turn off)
    0:00.50 - 0:02.80 | NARRATOR | Every night, something waits in the closet.
    0:03.00 - 0:05.20 | SHADE    | I have come for your *sleep.*
    0:07.00 - 0:08.40 | WREN     | Is that *all?*
    0:12.00 - 0:13.60 | WREN     | *Three* out of ten.
