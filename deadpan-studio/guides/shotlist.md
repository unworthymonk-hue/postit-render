# shotlist.json

    {"meta":  {"title": "...", "set": "street", "monster": "vendor", "fps": 30, "duration": 10.0,
               "audio": "voice.wav", "plate": null, "seed": 7},
     "lines": [{"start": 0.4, "end": 2.5, "who": "VENDOR", "text": "Insert. One. *SOUL.*"}],
     "shots": [{"start": 0.0, "end": 2.7, "camera": "monster_low", "push": 1.14,
                "beats": [{"t": 0.25, "who": "monster", "do": "wake"}]}]}

* Shots must follow each other with no gap or overlap and the last must end at `duration`.
* `t` inside a beat is seconds from the start of that shot.
* Lines drive lip-sync and captions. To change words or timing, edit `lines` here (keep the voiceover in step), or make a fresh project with `new`.
* `seed` changes rain, ripples, blink timing and window lights.

## Cameras
| name | use it for |
|---|---|
| `hero_close` | Wren head-on, the deadpan shot |
| `hero_medium` | Wren to the knees; fits the score paddle |
| `monster_close` | monster face and mouth |
| `monster_low` | monster looming, looked up at |
| `ots_hero` | over Wren's shoulder at the monster |
| `two` | both characters (widens to include the paddle and claws) |
| `wide` | establishing |
| `high` | looking down, isolation |

In `monster_close` and `monster_low` Wren is moved off-screen automatically, so he is never half-cropped at the edge.

`push` 1.0 is locked off; 1.07 gentle; 1.15 strong.
After any edit run `preview NAME`. Approvals expire automatically.
