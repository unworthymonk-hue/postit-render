"""Seven signature light rigs, as data (from the uploaded v2 cinema grade).

Offsets are (x, y, z) from the shot origin, in the v2 frame where +y points BEHIND the
subject. The builder maps +y to minus the character's forward vector, so rims sit behind
the hero for any Mixamo heading. Energies are Blender watts. Area lights are sized in metres.

Each light: (name, kind, offset, energy, colour, size, target). target "subject" aims the
light at the chest; None leaves it pointing along its default axis.
"""

SUBJECT_OFFSET = (0.0, 0.0, 1.3)

PRESETS = {
    "night_bedroom": [
        ("Key_PhoneCyan", "AREA", (0.15, -0.55, 1.25), 4.5, (0.62, 0.85, 1.0), 0.30, "subject"),
        ("Rim_MoonBlue", "AREA", (-1.4, 1.6, 2.3), 75.0, (0.22, 0.54, 1.0), 1.1, "subject"),
        ("Fill_WarmLamp", "POINT", (1.5, 1.8, 1.2), 28.0, (1.0, 0.55, 0.22), 0.25, None),
    ],
    "vault_alarm": [
        ("Key_Overhead", "AREA", (0.0, -0.6, 3.2), 95.0, (0.82, 0.90, 1.0), 1.4, "subject"),
        ("Rim_RedAlarm", "AREA", (0.0, 3.4, 2.5), 320.0, (1.0, 0.10, 0.08), 1.8, "subject"),
        ("Side_RedPulse", "POINT", (-1.9, 0.4, 2.4), 240.0, (1.0, 0.06, 0.05), 0.2, None),
    ],
    "tokyo_neon": [
        ("Key_NeonCyan", "AREA", (-3.6, -1.2, 3.5), 580.0, (0.04, 0.88, 1.0), 2.8, "subject"),
        ("Rim_NeonMag", "AREA", (3.6, 2.5, 3.6), 620.0, (1.0, 0.12, 0.56), 2.8, "subject"),
        ("Back_NeonGold", "AREA", (-1.2, 6.0, 4.0), 420.0, (1.0, 0.78, 0.14), 3.0, "subject"),
    ],
    "desert_blast": [
        ("Key_Fireball", "AREA", (2.2, 3.5, 2.4), 850.0, (1.0, 0.42, 0.08), 2.6, "subject"),
        ("Fill_DuskSky", "AREA", (-2.6, -2.5, 3.8), 120.0, (0.28, 0.44, 0.88), 3.5, "subject"),
    ],
    "xray_studio": [
        ("Key_TopSteel", "AREA", (0.0, -0.5, 2.8), 260.0, (1.0, 0.97, 0.92), 1.2, "subject"),
        ("Rim_AmberGlow", "AREA", (-2.2, 1.4, 1.6), 190.0, (1.0, 0.58, 0.16), 1.0, "subject"),
        ("Fill_CyanSpec", "AREA", (2.0, -1.8, 0.9), 110.0, (0.45, 0.85, 1.0), 1.0, "subject"),
    ],
    "sunset_beach": [
        ("Rim_GoldenSun", "AREA", (-2.4, 5.2, 2.6), 520.0, (1.0, 0.56, 0.18), 2.4, "subject"),
        ("Key_WarmBounce", "AREA", (2.2, -2.4, 2.0), 150.0, (1.0, 0.82, 0.58), 2.2, "subject"),
        ("Fill_CoolSky", "AREA", (-1.6, -2.6, 3.4), 60.0, (0.55, 0.62, 0.95), 3.0, "subject"),
    ],
    "space_globe": [
        ("Key_Solar", "AREA", (-4.5, -7.5, 4.5), 950.0, (1.0, 0.97, 0.92), 4.2, "subject"),
        ("Rim_AtmoCyan", "AREA", (5.5, 4.5, 2.5), 380.0, (0.20, 0.74, 1.0), 3.5, "subject"),
    ],
}
