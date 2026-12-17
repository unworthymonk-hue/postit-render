# Acting actions

A beat is `{"t": seconds-from-shot-start, "who": "hero" | "monster" | "camera", "do": "...", "value": optional}`.
Moves ease in about 0.15 to 0.3 s. Leave at least 0.3 s between big moves; stillness is part of the joke.

## Hero (Wren)
* Expressions (set lids, brows and resting mouth): `neutral`, `deadpan`, `judging`, `surprised`, `worried`, `smug`, `happy`, `angry`
* Eyes: `blink`, `eyes_left`, `eyes_right`, `eyes_up`, `eyes_down`, `eyes_center`
* Head: `look_camera`, `look_monster`, `head_reset`, `chin_tuck`, `chin_up`, `look_down`, `tilt_left`, `tilt_right`, `nod`, `shake_head`, `brow_raise`
* Arms: `paddle` (`"value": "2/10"`), `paddle_down`, `shrug`, `point`, `wave`, `hands_on_hips`, `arms_rest`
* Light: `headlamp_on`, `headlamp_off` (the beam lights the monster)
* Body: `lean_in`, `stand_up`, `step_back`

Wren blinks and breathes by himself. Lip-sync is automatic from the voiceover.

## Monster (every monster, including your own specs)
`neutral`, `lean_in`, `lean_back`, `throw_up`, `reach`, `arms_rest`, `slump`, `shake`, `wake` (eyes flicker on), `awake`, `sleep`, `angry`, `sad`

## Camera
`{"who": "camera", "do": "shake"}` shakes the camera for 10 frames (impacts).

## Recipes
* Deadpan reaction: `look_camera`, `deadpan` at 0; `blink` at 0.45; `eyes_right` at 0.75; `chin_tuck` at 1.0.
* Silent judgment: `look_monster`, then `judging` 0.05 s later.
* Punchline: `head_reset`, `look_camera`, `deadpan` at 0; `headlamp_on` at 0.2; `paddle` (value) at 0.45; monster `slump` about 1 s later.
* Monster entrance: `sleep` at 0, `wake` at 0.25, `lean_in` at 0.45, `reach` later, camera `shake` on the biggest moment.
