# 2D Character Acting, Timing & Deadpan-to-Drama Choreography

Animation lives or dies on **acting beats and comedic/dramatic timing**—never sliding lifeless cutouts across a room. Read `modules/character-acting/acting-choreography-bible.md` before animating any cast member.

## 5 Core Acting Laws

1. **Eye-Lead Before Every Reaction (4–6 Frames):** Always shift `lookX` / `lookY` toward the new focus (a threat, a prop, another speaker) `4 to 6 frames` BEFORE the head tilts or the mouth opens.
2. **Zero Frozen Mannequins:** Every visible character maintains continuous breathing, unique staggered `blinkOffsetFrames` (e.g., `0`, `37`, `71`), and subtle posture/hand life.
3. **Deadpan vs. High-Energy Contrast:** Contrast calm, heavy-lidded `deadpan` heroes (slow blink, minimal movement, casual sipping) against agitated, gesturing, leaning-in antagonists (`angry_v`, `wide_yell`, `slam_table`). That contrast creates viral comedic and dramatic tension.
4. **Smooth 6–8 Frame Syllable Lip-Sync:** Drive `isTalking={true}` strictly during spoken voiceover windows so mouths never flap during silence or flicker every 2 frames.
5. **Staggered Depth Staging:** Place foreground characters at slightly larger scale (`scale={1.12}`) and midground/background characters slightly smaller (`scale={0.88–0.96}`) at staggered X/Y planes—never a flat side-by-side lineup.
