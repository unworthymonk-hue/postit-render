# Storyboard Beat Sheet & SFX Manifest Template

## Shot-by-Shot Blueprint Table (Mode A Demo: *The Midnight Diner*)

| Shot # | Time & Frames (30fps) | 2D Set & Lighting Mood | Camera Move | Character Positions & Actions | Transition |
| --- | --- | --- | --- | --- | --- |
| **Shot 01** | `0.0–3.2s` (`f0–96`) | `RainyNightStreet2D` (`rainy_street_noir`) | `tracking_follow` (pan left, `1.0 -> 1.06`) | Kai (`walk_and_hold`, coffee cup) walks across wet sidewalk; Tall Man watches from deep right | 7f `FastForegroundWipe2D` |
| **Shot 02** | `3.2–6.8s` (`f96–204`) | `MidnightDinerInterior2D` (`warm_diner_night`) | `dialogue_drift` (`1.0 -> 1.09`, `impactFrames={[52]}`) | Tall Man (`lean_forward` -> `slam_table` at `f52`); Kai (`sit_relaxed` -> `sip_drink`, `deadpan`) | Hard cut |
| **Shot 03** | `6.8–8.93s` (`f204–268`) | `MidnightDinerInterior2D` Tight (`warm_diner_night`) | `slow_push_in` (`1.48 -> 1.64`) | Kai tight close-up: eye-lead glance, `skeptical` brow lift, deadpan lip-sync, steam curls | Hard cut |
| **Shot 04** | `8.93–10.0s` (`f268–300`) | Opaque Title Card | Static 2D | `OpaqueLuxuryChapterCard` (`EPISODE I` / `THE MIDNIGHT DINER`) | End |

## `public/sfx_cues.json` Schema

```json
{
  "fps": 30,
  "cues": [
    { "frame": 0, "timestamp_sec": 0.0, "sfx_type": "night_rain_street_bed", "volume": 0.45 },
    { "frame": 89, "timestamp_sec": 2.97, "sfx_type": "fast_whip_wipe_whoosh", "volume": 0.65 },
    { "frame": 96, "timestamp_sec": 3.2, "sfx_type": "diner_rain_on_glass_bed", "volume": 0.35 },
    { "frame": 148, "timestamp_sec": 4.93, "sfx_type": "heavy_table_slam_impact", "volume": 0.85 },
    { "frame": 268, "timestamp_sec": 8.93, "sfx_type": "cinema_sub_bass_boom", "volume": 0.80 }
  ]
}
```
