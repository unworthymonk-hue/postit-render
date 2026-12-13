# 2D Cinema Atmosphere, Weather VFX & Luxury Title Cards

Turn crisp 2D scenes into living films with deterministic weather, airborne dust motes inside light cones, rising coffee/food steam, security-camera/CRT glitch overlays, radial vignettes, and opaque luxury chapter cards.

Import and use `modules/2d-atmosphere/Atmosphere2DVfx.tsx`.

## 5 Atmosphere Rules

1. **Deterministic Seeded Particles Only:** Every raindrop, dust mote, and steam curl uses pure modular arithmetic from `useCurrentFrame()`—never `Math.random()`.
2. **Angled Rain + Puddle Splash Ripples:** On exterior night/storm shots, pair angled falling rain streaks (`mode="rain"`) with expanding ground puddle splash rings along the sidewalk/asphalt Y-band so rain physically hits the 2D world.
3. **Dust Motes & Steam:** Inside dark diners or bedrooms, use `mode="dust"` (tiny warm floating motes) or `SteamCurls2D` rising gently above hot coffee mugs or grills.
4. **Clean Cinema Subtitles (Zero Grey Bars):** Never cover the bottom of the frame with a giant translucent grey box. If subtitles are explicitly requested, use `CinemaSubtitle2D` (clean white bold sans-serif with crisp dark ink stroke and optional red/gold emphasis word).
5. **Opaque Luxury Chapter Cards:** Always place `OpaqueLuxuryChapterCard` inside a strictly non-overlapping `<Series.Sequence>` so background scenes never bleed through.
