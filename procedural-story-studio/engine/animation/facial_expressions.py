"""Eyebrow and mouth shapes per emotion, plus talking mouth movement."""

from __future__ import annotations

import math

# emotion: (brow angle, mouth width, mouth height)
EXPRESSIONS = {
    "neutral": (0.0, 1.0, 1.0),
    "happy": (0.0, 1.25, 1.5),
    "sad": (-0.38, 0.75, 0.9),
    "angry": (0.40, 0.9, 1.0),
    "surprised": (0.0, 0.7, 3.0),
    "determined": (0.22, 0.95, 0.8),
}


def face_pose(pose: dict, emotion: str) -> None:
    angle, width, height = EXPRESSIONS[emotion]
    pose["rot"]["brow_l"][1] = -angle
    pose["rot"]["brow_r"][1] = angle
    if pose["mouth"] == [1.0, 1.0]:  # the action did not set its own mouth
        pose["mouth"] = [width, height]


def speaking_mouth(t: float) -> list[float]:
    """Mouth scale while a line is being spoken."""
    openness = abs(math.sin(t * 11.0)) * (0.6 + 0.4 * abs(math.sin(t * 3.7)))
    return [1.0, 0.8 + 3.0 * openness]
