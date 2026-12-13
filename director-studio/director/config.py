"""Single source of truth: paths, render presets, camera and safe-zone rules.

No bpy import here, so check_library.py and the unit tests run in plain Python.
Override the library location with SHORTS_LIBRARY_DIR (used by the smoke tests).
"""
from pathlib import Path
import os

PIPELINE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = PIPELINE_DIR.parent
LIBRARY_DIR = Path(os.environ.get("SHORTS_LIBRARY_DIR", PROJECT_DIR / "library"))
OUTPUT_DIR = Path(os.environ.get("SHORTS_OUTPUT_DIR", PROJECT_DIR / "out"))
PLANS_DIR = PIPELINE_DIR / "plans"

FPS = 30

PRESETS = {
    "preview": {"width": 540, "height": 960, "samples": 16},
    "final": {"width": 1080, "height": 1920, "samples": 64},
}

# Real-world heights the imported characters are scaled to (metres).
HERO_HEIGHT_M = 1.85
MONSTER_HEIGHT_M = 2.6

# Every shot is built in its own world region so sets never collide.
SHOT_SPACING_M = 120.0

# Camera: VERTICAL sensor fit makes sensor height drive framing on 9:16.
CAMERA_SENSOR_HEIGHT_MM = 24.0
MONSTER_MIN_FILL = 0.72  # monster fills at least this share of frame height

# Mocap segments inside one shot overlap by this many frames (NLA blend-in).
BLEND_FRAMES = 8

# Phone sits in the right hand, held at eye line via an IK chain.
PHONE_DIMS_M = (0.075, 0.155, 0.012)   # width, height, thickness
# (right, forward, up) from the Head bone's head. That point sits at the base of the skull,
# and the eyes are about 6-8 cm above it, so +0.06 puts the screen at eye line.
PHONE_EYE_OFFSET = (0.10, 0.28, 0.06)

# Frame layout, all values are fractions of the frame, v measured from the bottom.
HUD_BAND_V = (0.90, 0.95)               # top-centre HUD stadium pill
HUD_WIDTH_FRAC = 0.46
CAPTION_CENTER_X = 0.42                 # sits left of the Shorts action buttons
CAPTION_BANDS_V = (0.34, 0.30, 0.38, 0.26, 0.42, 0.58)  # first clear band wins
CAPTION_FONT_V = 0.036
FRAME_LEFT_CLEAR = 0.05
FRAME_RIGHT_CLEAR = 0.15                # Shorts action buttons
FRAME_BOTTOM_CLEAR = 0.22               # YouTube title and progress UI
RECT_PAD = 0.01

# Compositor glow. Anything emitting at or below GLOW_THRESHOLD never blooms, so
# captions (0.95) and HUD labels (0.85) stay razor sharp. Wall signs (3.0) still glow.
GLOW_THRESHOLD = 1.35   # v2 tuned: only genuinely hot emitters bloom
GLOW_SIZE = 6
GLOW_MIX = -0.30        # negative mix keeps the image sharp and adds a tight halo
CAPTION_EMISSION = 0.95
HUD_EMISSION = 0.85

LIGHT_PALETTES = {
    "cool_cyan": {"key": (0.45, 0.9, 1.0), "rim": (0.2, 0.35, 1.0), "key_w": 220.0, "rim_w": 120.0},
    "red_strobe": {"key": (1.0, 0.12, 0.06), "rim": (1.0, 0.05, 0.02), "key_w": 260.0, "rim_w": 160.0},
    "neon": {"key": (0.2, 0.95, 1.0), "rim": (1.0, 0.2, 0.85), "key_w": 300.0, "rim_w": 240.0},
    "warm_sunset": {"key": (1.0, 0.62, 0.3), "rim": (1.0, 0.45, 0.2), "key_w": 320.0, "rim_w": 120.0},
    "monster_rim": {"key": (0.9, 0.9, 1.0), "rim": (1.0, 0.1, 0.05), "key_w": 280.0, "rim_w": 320.0},
}
LIGHT_CUTOFF_M = 12.0  # keeps each shot's lights from touching its neighbours

# Colour and material look, applied after the world and materials are built (see look.py).
LOOK = {
    "view_transform": "AgX",
    "look": "AgX - Punchy",
    "exposure": 0.05,
    "gamma": 1.0,
    "hdri_camera_strength": 0.75,  # sky seen by the camera
    "hdri_light_strength": 0.18,   # sky used for ambient light; low keeps shadows deep
    "saturation": 1.28,
    "value": 0.88,
    "cloth_roughness": 0.78,       # kills plastic shine on cloth
    "skin_roughness": 0.52,
    "specular_max": 0.22,          # caps Specular IOR Level on non-metal, non-eye materials
    "sss_weight": 0.10,            # warm subsurface on skin, so faces are not grey putty
    "sss_scale": 0.015,
}

# Split-tone grade and edge vignette, run on the compositor after the glow.
GRADE = {
    "lift": (0.985, 0.995, 1.015),   # cool shadows
    "gamma": (1.0, 1.0, 1.0),
    "gain": (1.025, 1.005, 0.975),   # warm highlights
    "vignette": 0.18,                # 0 disables the vignette
}
