"""Voice analysis for lip-sync, plus a tiny synthesiser for the built-in demo."""
import re
import wave

import numpy as np

VOICES = {"WREN": (390, 0.22), "VENDOR": (104, 0.36), "SHADE": (82, 0.38), "NARRATOR": (190, 0.28)}


def load(path):
    try:
        import aud
        sound = aud.Sound(str(path))
        return sound.data().mean(axis=1), int(sound.specs[0])
    except Exception:
        with wave.open(str(path), "rb") as w:
            if w.getsampwidth() != 2:
                raise ValueError("please export the voice file as a 16-bit WAV")
            raw = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
            return raw.reshape(-1, w.getnchannels()).mean(axis=1), w.getframerate()


def duration(path):
    data, rate = load(path)
    return len(data) / rate


def envelope(path, fps):
    """Loudness per video frame, 0 to 1."""
    data, rate = load(path)
    hop = rate / fps
    rms = np.array([np.sqrt(np.mean(np.square(data[int(i * hop):int((i + 1) * hop)])))
                    if int((i + 1) * hop) > int(i * hop) and int(i * hop) < len(data) else 0.0
                    for i in range(int(len(data) / hop) + 1)])
    voiced = rms[rms > 1e-4]
    ref = np.percentile(voiced, 92) if len(voiced) else 1.0
    return np.clip(rms / ref, 0, 1)


def mouth_samples(line, env, fps):
    """(time, loudness, vowel) every two frames through one line."""
    vowels = [c for c in line["text"].lower() if c in "aeiouy"] or ["a"]
    a, b = line["start"], line["end"]
    out, t, i = [], a, 0
    while t < b:
        if env is not None:
            f = int(t * fps)
            level = float(env[f:f + 2].max()) if f < len(env) else 0.0
        else:
            level = (0.75, 0.25, 0.9, 0.1)[i % 4]
        out.append((t, level, vowels[min(int((t - a) / (b - a) * len(vowels)), len(vowels) - 1)]))
        t, i = t + 2 / fps, i + 1
    return out


def viseme(level, vowel):
    if level < 0.14:
        return "rest"
    if level < 0.38:
        return "small"
    if vowel in "ou":
        return "o"
    return "open" if level < 0.78 else "wide"


def synth(path, lines, total, sfx=(), seed=3):
    """Rain, blip-voices and two sound effects, so the demo has audio without any download."""
    sr = 44100
    n = int(total * sr)
    rng = np.random.default_rng(seed)
    out = np.convolve(rng.standard_normal(n), np.ones(10) / 10, "same") * 0.045

    def add(start, signal):
        s = int(start * sr)
        seg = signal[:max(0, n - s)]
        out[s:s + len(seg)] += seg

    for line in lines:
        words = re.sub(r"[^A-Za-z ]", " ", line["text"]).split() or ["a"]
        count = sum(max(1, len(re.findall(r"[aeiouy]+", w.lower()))) for w in words)
        step = (line["end"] - line["start"]) / count
        base, amp = VOICES.get(line["who"], (200, 0.25))
        for i in range(count):
            m = max(200, int(step * 0.78 * sr))
            t = np.arange(m) / sr
            f = base * (1 + 0.2 * rng.uniform(-1, 1))
            tone = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3, 4)) / 1.6
            env = np.minimum(1, t / 0.012) * np.minimum(1, (t[-1] - t) / 0.035)
            add(line["start"] + i * step, tone * env * amp)
    for when, kind in sfx:
        if kind == "click":
            m = int(0.03 * sr)
            add(when, rng.standard_normal(m) * np.exp(-np.arange(m) / (0.004 * sr)) * 0.6)
        else:
            t = np.arange(int(0.45 * sr)) / sr
            add(when, (np.sin(2 * np.pi * 1318 * t) + 0.6 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 8) * 0.25)
    pcm = (np.clip(out, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
