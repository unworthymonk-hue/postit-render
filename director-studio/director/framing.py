"""Pure framing and retarget math. No bpy import, fully unit-testable."""
from __future__ import annotations
import math

import config


def distance_for_fill(object_height_m: float, focal_mm: float,
                      sensor_height_mm: float, fill: float) -> float:
    """Camera distance at which an object of the given height fills `fill` of frame height.

    Visible height at depth d is d * sensor / focal, so d = h * focal / (fill * sensor).
    """
    if fill <= 0:
        raise ValueError("fill must be positive")
    return object_height_m * focal_mm / (fill * sensor_height_mm)


def retarget_location_factor(char_rest_len: float, clip_rest_len: float) -> float:
    """Multiplier for a clip's Hips location keys so root bob matches the character.

    Both lengths are Hips-to-Head rest distances in armature data units. Mixamo
    rigs share proportions, so the ratio converts units (cm vs m) and keeps bob
    proportional to the character's size.
    """
    if clip_rest_len <= 0 or char_rest_len <= 0:
        raise ValueError("rest lengths must be positive")
    return char_rest_len / clip_rest_len


Rect = tuple[float, float, float, float]  # x0, y0, x1, y1 in frame fractions, v from bottom


def caption_rect(center_x: float, center_v: float, text: str, font_v: float = config.CAPTION_FONT_V,
                 aspect: float = 9 / 16) -> Rect:
    """Estimated on-screen box for a one-line caption.

    Average glyph advance is about 0.55 em. Width is measured in frame-width
    fractions, so divide the em size by the frame aspect.
    """
    char_w = 0.55 * font_v / aspect
    width = min(0.9, char_w * max(1, len(text)))
    x0 = center_x - width / 2
    x1 = center_x + width / 2
    y0 = center_v - font_v * 0.6
    y1 = center_v + font_v * 0.6
    return (x0, y0, x1, y1)


def rects_overlap(a: Rect, b: Rect, pad: float = config.RECT_PAD) -> bool:
    return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])


def inside_safe_area(r: Rect) -> bool:
    """True when a rect respects the Shorts UI margins."""
    return (r[0] >= config.FRAME_LEFT_CLEAR
            and r[2] <= 1.0 - config.FRAME_RIGHT_CLEAR
            and r[1] >= config.FRAME_BOTTOM_CLEAR)


def choose_caption_band(text: str, blockers: list[Rect],
                        center_x: float = config.CAPTION_CENTER_X) -> tuple[float, bool]:
    """Pick the first caption band whose box clears every blocker and the safe area.

    Returns (center_v, clear). When every band collides, the first band is
    returned with clear=False so the caller can warn.
    """
    for v in config.CAPTION_BANDS_V:
        r = caption_rect(center_x, v, text)
        if inside_safe_area(r) and not any(rects_overlap(r, b) for b in blockers):
            return v, True
    return config.CAPTION_BANDS_V[0], False


def phone_eye_point(head: tuple[float, float, float], right: tuple[float, float, float],
                    forward: tuple[float, float, float],
                    offset: tuple[float, float, float] = config.PHONE_EYE_OFFSET) -> tuple[float, float, float]:
    """World point for the phone centre: an offset from the head along right, forward and up."""
    r, f, u = offset
    return (head[0] + right[0] * r + forward[0] * f,
            head[1] + right[1] * r + forward[1] * f,
            head[2] + right[2] * r + forward[2] * f + u)


def unit(v: tuple[float, float, float]) -> tuple[float, float, float]:
    n = math.sqrt(sum(c * c for c in v))
    if n < 1e-9:
        raise ValueError("zero-length vector")
    return tuple(c / n for c in v)
