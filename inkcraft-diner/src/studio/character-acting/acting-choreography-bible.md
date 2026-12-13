# InkCraft 2D Acting Choreography Bible

## 1. The Deadpan Punchline Beat (45 Frames / 1.5s)
1. **Beat 1 (`f0–12`):** Hold complete stillness (`deadpan`, `lookX={-0.2}` looking down at coffee/prop) while the antagonist finishes yelling.
2. **Beat 2 (`f12–18`):** Slow eye-lead glance (`lookX: -0.2 -> +0.65`) + single slow blink (`f14–17`).
3. **Beat 3 (`f18–24`):** Subtle single-brow `skeptical` lift + `2deg` head tilt.
4. **Beat 4 (`f24–45`):** Smooth 7-frame lip-sync delivery (`isTalking={true}`) with minimal relaxed hand motion.

## 2. The Table-Slam Intimidation Beat (30 Frames / 1.0s)
1. **Anticipation (`f0–8`):** Antagonist leans back slightly and raises right fist (`action="slam_table"`, `actionStartFrame={f0}`).
2. **Impact (`f12`):** Fist hits table; trigger `Cinema2DCameraRig` `impactFrames={[f0 + 12]}` (`impactStrength={14}`) and log `table_slam_impact` in `public/sfx_cues.json`.
3. **Hold (`f12–30`):** Hold `lean_forward` glare (`angry_v`, `teeth_grit`) while Hero doesn't even flinch.

## 3. Casual Sipping Cycle (`action="sip_drink"`)
1. **Lift (`f0–14`):** Hand with locked `coffee_cup` rises smoothly to mouth height.
2. **Sip (`f14–34`):** Mouth swaps to `sip_o`, eyes stay locked on the antagonist (`deadpan`).
3. **Lower (`f34–48`):** Hand lowers smoothly back to table rest.
