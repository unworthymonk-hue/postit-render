# Style bible (LOCKED)

This is the look every episode must keep. Do not change it for a normal episode. A redesign is a deliberate, versioned change the user asks for.

## May change per episode
The script and voiceover, the monster (preset or a new spec file), the set, the punchline text, camera choices and acting beats in `shotlist.json`, monster colors.

## Never changes
Wren, the outline, the shading, the light recipe, the caption style, the camera language, the frame size, the "one deadpan kid vs one monster" format.

## Wren (hero)
* A deadpan kid of about 9 who is never frightened. At most: a blink, a raised brow, a sideways glance. He scores monsters.
* About 3.5 heads tall: head 0.44 m wide, 0.38 deep, 0.36 tall (soft-cornered, not a ball); 1.24 m to the top of the head, 1.34 m with the cowlick.
* Face: large white eye ovals with dark rim, teal iris `#2D8F88`, black pupil, two catchlights, heavy upper lids by default, lower lids that rise for judging, dark brows, ball nose, blush, three freckles per cheek, copper hair `#8A4326` with one comma-shaped cowlick.
* Outfit: plum quilted vest `#6E3470` with a tall collar and gold zip, cream sleeves `#EADDC2`, teal shorts `#1F6E72`, white socks, dark shoes with reflective strips, orange headlamp `#F28A22` on a dark strap.
* Prop: the score paddle (cream face, red rim, `N/10` in ink).
* Signature acting: deadpan, judging, eyes sliding sideways before the head turns, chin sinking into the collar, headlamp click, paddle score.

## Monsters (one per video; they talk with a jaw or mouth swap and light the scene with their own glow)
* `vendor` vending machine: burgundy shell, yellow eyes, orange brows, teeth in a dispenser mouth, glass window that lights Wren cool-blue.
* `shade` tall shadow: indigo skin, pale glowing eyes with slit pupils, horns, wide grin.
* `bogle` small round creature: green skin, three yellow eyes, big ears, short legs, long arms.
* `lurker` very tall creature: plum skin, one big orange eye, antennae with glowing tips, long arms and legs.
* New monsters: a JSON spec in `monsters/` (guides/extending.md). Every monster needs a silhouette readable at thumbnail size, one glowing feature, and a mouth that clearly opens.

## Sets
`street` (rainy night: wall with lit windows, hedge, curb, lamp, wet ground, ripples, rain), `bedroom` (moon window, bed, bedside lamp), `plate` (the user's own 9:16 backdrop with a dark floor).

## Look constants (`studio/config.py`, `studio/core.py`, `studio/sets.py`)
* Ink outline `#1A1220`, inverted hull, 3.4 px on a 1280-tall frame in every shot; smaller parts thinner.
* Three soft toon tones (`TOON_STOPS`), cool night tint, spill from nearby lights, rim light only where light lands, soft contact shadow under every character.
* Sets are 20 percent darker than characters (`SET_DIM`). Night frames average about one fifth brightness.
* Lights: cool key (front-left-above) and violet fill; warm street lamp, cool vendor glass, warm headlamp. Soft round glows. No light shafts, no depth-of-field blur.
* Captions: bold white, black outline, key words red `#FF5650`, about 77 percent down the frame, at most 4 words per chunk, faces always above the caption zone.
* 9:16, 30 fps, 1080x1920 final.

## Camera and rhythm
Head-on close-ups for the deadpan; low angle for monsters; over-the-shoulder for confrontations; slow push-in 3-16 percent; locked off when stillness is the joke; shake only for impacts. Cut on every line, median shot 1.5-3 s, give pauses a reaction shot, hold the punchline.

## Episode formula (25-60 s)
Hook (monster or narrator, first 2 s) / threat / Wren's deadpan reaction / the monster escalates / Wren's dry last line with the paddle score.
