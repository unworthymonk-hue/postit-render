# Storyboarding, Aspect Ratios & Pacing Architecture

Before coding scenes, map every voiceover beat into a disciplined shot list with deliberate shot-scale rotation, clean pacing, and exact audio-frame sync.

## Dual-Format Framing Rules
- **9:16 Vertical Shorts (`1080x1920` @ 30fps):** Keep hero faces and key action inside the center safe zone (`y: 280..1460`) so TikTok/Shorts/Reels UI buttons and captions never obscure expressions.
- **16:9 Widescreen YouTube (`1920x1080` @ 30fps):** Expand horizontal architectural wings (more booths, windows, lockers, or street storefronts) and use Rule-of-Thirds left/right dialogue framing.

## Shot-Scale Rotation & Transition Ratio
Never run two identical framing scales back-to-back. Rotate across:
1. *Wide Establishing* (shows full 5-plane 2D world + weather/lighting mood)
2. *Medium Tracking / Two-Shot* (staggered depth conversation or walk)
3. *Over-the-Shoulder / Booth Confrontation* (dramatic size contrast)
4. *Tight Reaction Close-Up* (heavy-lidded eye-lead glance + punchline)

Transition budget: `75%` motivated hard cuts on dialogue/action peaks, `15%` snappy 6–8 frame `FastForegroundWipe2D`, `10%` `OpaqueLuxuryChapterCard` act breaks. Always export `public/sfx_cues.json`.
