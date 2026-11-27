"""Original sound effects and music synthesised in code (no downloaded assets)."""

from __future__ import annotations

import numpy as np

from core.constants import SAMPLE_RATE


def _time(seconds: float) -> np.ndarray:
    return np.arange(round(seconds * SAMPLE_RATE)) / SAMPLE_RATE


def _tone(freq, seconds: float, decay: float = 4.0) -> np.ndarray:
    t = _time(seconds)
    attack = np.minimum(1.0, t / 0.008)
    return np.sin(2 * np.pi * freq * t) * np.exp(-decay * t) * attack


def _noise(seconds: float, rng, smooth: int = 1) -> np.ndarray:
    noise = rng.uniform(-1, 1, len(_time(seconds)))
    return np.convolve(noise, np.ones(smooth) / smooth, mode="same")


def _sequence(parts: list[np.ndarray], gap: float) -> np.ndarray:
    step = round(gap * SAMPLE_RATE)
    out = np.zeros(step * (len(parts) - 1) + max(len(p) for p in parts))
    for index, part in enumerate(parts):
        out[index * step:index * step + len(part)] += part
    return out


def _sweep(start: float, end: float, seconds: float) -> np.ndarray:
    t = _time(seconds)
    phase = 2 * np.pi * (start * t + (end - start) * t**2 / (2 * seconds))
    return np.sin(phase) * np.sin(np.pi * t / seconds)


def effect(name: str, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    if name == "bell":
        sound = (_tone(880, 1.4, 3) + 0.6 * _tone(1318, 1.4, 4)) * 0.6
    elif name == "pop":
        sound = _sweep(300, 900, 0.14)
    elif name == "whoosh":
        sound = _noise(0.6, rng, 12) * np.sin(np.pi * _time(0.6) / 0.6) * 2.0
    elif name == "surprise":
        sound = _sweep(250, 1100, 0.45)
    elif name == "coin":
        sound = _sequence([_tone(988, 0.25, 9), _tone(1319, 0.6, 5)], 0.09)
    elif name == "laugh":
        sound = _sequence([_tone(420 - 35 * i, 0.13, 14) for i in range(5)], 0.16)
    elif name == "steps":
        sound = _sequence([_noise(0.09, rng, 30) * np.exp(-35 * _time(0.09)) * 3
                           for _ in range(7)], 0.32)
    elif name == "cheer":
        t = _time(1.6)
        wobble = 0.7 + 0.3 * np.sin(2 * np.pi * 7 * t)
        sound = _noise(1.6, rng, 6) * wobble * np.sin(np.pi * t / 1.6) * 1.2
    else:
        raise ValueError(f"unknown sound effect '{name}'")
    return np.clip(sound, -1, 1).astype(np.float32)


# mood: (beats per minute, chords as note frequencies)
MOODS = {
    "calm": (76, ((262, 330, 392), (220, 262, 330), (175, 220, 262), (196, 247, 294))),
    "happy": (116, ((262, 330, 392), (349, 440, 523), (392, 494, 587), (349, 440, 523))),
    "sad": (60, ((220, 262, 330), (175, 220, 262), (147, 175, 220), (165, 196, 247))),
    "tense": (96, ((147, 175, 220), (156, 185, 233), (147, 175, 220), (139, 165, 208))),
    "triumphant": (124, ((262, 330, 392), (392, 494, 587), (440, 523, 659), (349, 440, 523))),
}


def music(mood: str, seconds: float) -> np.ndarray:
    """A soft arpeggio loop with fades at both ends."""
    bpm, chords = MOODS[mood]
    beat = 60 / bpm
    out = np.zeros(round(seconds * SAMPLE_RATE) + 1, dtype=np.float32)
    for index in range(int(seconds / (beat / 2)) + 1):
        chord = chords[(index // 8) % len(chords)]
        note = (_tone(chord[index % 3] * 1.0, beat, 3.5) * 0.5).astype(np.float32)
        start = round(index * beat / 2 * SAMPLE_RATE)
        length = max(0, min(len(note), len(out) - start))
        out[start:start + length] += note[:length]
    fade = min(len(out) // 2, round(0.4 * SAMPLE_RATE))
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out
