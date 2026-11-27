"""Turn a scene's actions and speech times into per-frame character states."""

from __future__ import annotations

import math

from engine.animation.facial_expressions import speaking_mouth
from engine.animation.movement import SPEEDS, blend, neutral, pose
from engine.models import Action

BLEND_SECONDS = 0.25
MAX_TRAVEL = 2.2  # metres, keeps walking characters on the stage


def stage_positions(count: int, orientation: str) -> list[tuple[float, float]]:
    """Home positions, closer together for narrow vertical frames."""
    gap = 1.05 if orientation == "vertical" else 1.7
    return [((i - (count - 1) / 2) * gap, 0.35 * (i % 2)) for i in range(count)]


def _heading(dx: float, dy: float) -> float:
    return math.atan2(dx, -dy)


def _active(actions: list[Action], progress: float) -> tuple[int, Action | None]:
    found = (-1, None)
    for index, action in enumerate(actions):
        if action.start <= progress:
            found = (index, action)
    if found[1] and progress > found[1].end:
        return (-1, None)
    return found


def _travel(actions: list[Action], duration: float) -> float:
    total = sum(SPEEDS.get(a.action_type, 0) * (a.end - a.start) * duration for a in actions)
    return min(total, MAX_TRAVEL)


def character_frames(
    actions: list[Action],
    duration: float,
    fps: int,
    home: tuple[float, float],
    facing: float,
    scale: float,
    speaking: list[tuple[float, float]],
) -> list[dict]:
    """States for every frame: position, heading and joint pose.

    A character that walks or runs enters from the side and arrives at `home`.
    """
    actions = sorted(actions, key=lambda a: a.start)
    distance = _travel(actions, duration)
    side = -1.0 if home[0] <= 0 else 1.0
    start_x = home[0] + side * distance
    total_move = sum(
        SPEEDS.get(a.action_type, 0) * (a.end - a.start) * duration for a in actions
    )
    frames = []
    for number in range(max(1, round(duration * fps))):
        t = number / fps
        progress = t / duration
        index, action = _active(actions, progress)

        moved = sum(
            SPEEDS.get(a.action_type, 0)
            * max(0.0, min(progress, a.end) - a.start) * duration
            for a in actions
        )
        x = start_x + (home[0] - start_x) * (moved / total_move if total_move else 1.0)
        moving = bool(action and action.action_type in SPEEDS and total_move)
        heading = _heading(-side, -0.25) if moving else facing

        current = neutral()
        if action:
            begin = action.start * duration
            span = (action.end - action.start) * duration
            current = pose(action.action_type, action.emotion, t - begin,
                           min(1.0, (t - begin) / span), scale)
            if index > 0 and t - begin < BLEND_SECONDS:
                previous = actions[index - 1]
                before = pose(previous.action_type, previous.emotion,
                              t - previous.start * duration, 1.0, scale)
                current = blend(before, current, (t - begin) / BLEND_SECONDS)
        else:
            current = pose("idle", "neutral", t, 0.0, scale)
        if any(a <= t < b for a, b in speaking):
            current["mouth"] = speaking_mouth(t)

        frames.append({"position": [x, home[1], 0.0], "heading": heading, **current})
    return frames
