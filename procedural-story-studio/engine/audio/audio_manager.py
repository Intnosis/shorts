"""WAV helpers and the final mix, using only NumPy and SoundFile."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf

from core.constants import SAMPLE_RATE
from core.exceptions import AudioError


def load_mono(path: Path) -> np.ndarray:
    """Read an audio file as mono float32 at the project sample rate."""
    try:
        data, rate = sf.read(str(path), dtype="float32", always_2d=True)
    except (RuntimeError, OSError) as error:
        raise AudioError(f"Corrupt or missing audio file {path.name}: {error}") from error
    mono = data.mean(axis=1)
    if rate != SAMPLE_RATE and len(mono):
        length = round(len(mono) * SAMPLE_RATE / rate)
        mono = np.interp(np.linspace(0, 1, length, endpoint=False),
                         np.linspace(0, 1, len(mono), endpoint=False), mono).astype(np.float32)
    return mono


def save(path: Path, samples: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), samples, SAMPLE_RATE, subtype="PCM_16")


class Mixer:
    """A fixed-length master track."""

    def __init__(self, seconds: float) -> None:
        self.track = np.zeros(max(1, round(seconds * SAMPLE_RATE)), dtype=np.float32)

    def add(self, samples: np.ndarray, start: float, gain: float = 1.0) -> None:
        offset = max(0, round(start * SAMPLE_RATE))
        length = min(len(samples), len(self.track) - offset)
        if length > 0:
            self.track[offset:offset + length] += samples[:length] * gain

    def result(self, ceiling: float = 0.95) -> np.ndarray:
        """Scale the whole track down if needed so it never clips."""
        peak = float(np.max(np.abs(self.track)))
        return self.track * (ceiling / peak) if peak > ceiling else self.track
