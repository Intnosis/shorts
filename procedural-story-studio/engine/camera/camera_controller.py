"""Plan camera movement that keeps the subjects framed in either orientation."""

from __future__ import annotations

import math

SENSOR = 36.0  # mm, applied to the longer image side (Blender AUTO fit)


def smooth(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def fit_distance(width: float, height: float, lens: float, aspect: float) -> float:
    """Distance at which a width x height area fits in a frame (aspect = w/h)."""
    long_tan = SENSOR / (2 * lens)
    tan_x = long_tan if aspect >= 1 else long_tan * aspect
    tan_y = long_tan / aspect if aspect >= 1 else long_tan
    return max(width / (2 * tan_x), height / (2 * tan_y))


def _bounds(frames: list[list[dict]], number: int, heights: list[float]):
    xs = [f[number]["position"][0] for f in frames]
    ys = [f[number]["position"][1] for f in frames]
    return min(xs), max(xs), sum(ys) / len(ys), max(heights)


def plan_camera(
    shot: str,
    frames: list[list[dict]],
    heights: list[float],
    aspect: float,
    focus: int = 0,
) -> list[dict]:
    """One {'position', 'target', 'lens'} per frame.

    `frames` holds the per-frame states of each character; `focus` is the
    character used for close-ups.
    """
    count = len(frames[0])
    result = []
    previous = None
    for number in range(count):
        u = smooth(number / max(1, count - 1))
        left, right, depth, tallest = _bounds(frames, number, heights)
        center_x = (left + right) / 2
        group_width = right - left + 1.5
        lens = 45.0
        yaw = 0.0
        if shot == "closeup":
            state = frames[focus][number]
            center_x, depth = state["position"][0], state["position"][1]
            target_z = heights[focus] * 0.82
            width, height, lens = 1.1, 1.2, 65.0
        else:
            width, height, target_z = group_width, tallest * 1.45, tallest * 0.58
            if shot == "wide":
                width, height, lens = group_width + 1.6, tallest * 2.1, 35.0
                target_z = tallest * 0.65
        distance = fit_distance(width, height, lens, aspect)
        if shot == "zoom":
            distance *= 1.28 - 0.38 * u
        elif shot == "wide":
            distance *= 1.06 - 0.10 * u
        elif shot == "pan":
            yaw = math.radians(-14 + 28 * u)
        else:
            yaw = math.radians(-3 + 6 * u)

        target = [center_x, depth, target_z]
        # Smooth tracking so the camera does not jitter with the characters.
        if previous and shot == "tracking":
            target = [p + (t - p) * 0.18 for p, t in zip(previous, target, strict=True)]
        previous = target
        distance = max(distance, 1.8)
        position = [target[0] + distance * math.sin(yaw),
                    target[1] - distance * math.cos(yaw),
                    target_z + distance * 0.10]
        result.append({"position": position, "target": target, "lens": lens})
    return result
