"""Everything you are likely to tune lives here."""
FPS = 30
SIZES = {"still": (540, 960), "acting": (360, 640), "demo": (720, 1280), "final": (1080, 1920)}
SAMPLES = {"still": 16, "acting": 8, "demo": 32, "final": 48}

# Toon shading: (light level, brightness). Three soft tones.
TOON_STOPS = [(0.0, 0.42), (0.10, 0.46), (0.16, 0.70), (0.34, 0.74), (0.42, 1.0)]
SET_DIM = 0.8                      # locations are darker than characters, so characters pop
NIGHT_TINT = (0.86, 0.89, 1.0)      # cool ambient multiplier on every toon surface
INK = "#1A1220"
OUTLINE = 0.0075                    # base outline thickness of big parts, in metres
OUTLINE_PX = 3.4                    # on-screen line weight (pixels on a 1280-tall frame), kept the same in every shot

WREN = dict(
    skin="#E8B48F", skin_shade="#CF9270", blush="#E08A7E", freckle="#AD6A52", hair="#8A4326",
    vest="#6E3470", vest_line="#46204A", sleeve="#EADDC2", shorts="#1F6E72", sock="#F1EEE6",
    shoe="#35333F", reflect="#CFF4FF", lamp="#F28A22", strap="#2C2831", eye="#F8F4EC",
    iris="#2D8F88", pupil="#110E15", tooth="#F4EFE0", mouth="#5B1E29", tongue="#C65868",
    paddle="#F4EEDC", paddle_rim="#C8402F")

CAPTION = dict(white="#FFFFFF", red="#FF5650", edge="#08070B", size=0.042, height=-0.27)
