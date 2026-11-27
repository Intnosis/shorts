"""Procedural poses. Pure functions, so they can be tested without Blender.

Angles are radians about the character's world axes while it faces -Y:
rx < 0 swings a hanging limb forward; knees bend with rx > 0; elbows with rx < 0.
The left arm (+X) rises sideways with ry < 0, the right arm with ry > 0.
"""

from __future__ import annotations

import math

from engine.animation.facial_expressions import face_pose

PI = math.pi
JOINTS = ("torso", "head", "mouth", "arm_l", "arm_r", "forearm_l", "forearm_r",
          "leg_l", "leg_r", "shin_l", "shin_r", "brow_l", "brow_r")
SPEEDS = {"walking": 1.1, "running": 2.6}  # metres per second


def neutral() -> dict:
    return {
        "rot": {j: [0.0, 0.0, 0.0] for j in JOINTS},
        "offset": [0.0, 0.0, 0.0],  # root movement in the character's own frame
        "tilt": 0.0,  # whole body rotation about X (falling)
        "mouth": [1.0, 1.0],  # width and height scale
    }


def _idle(p, t, u, s):
    p["offset"][2] = 0.008 * math.sin(t * 2.2)
    p["rot"]["arm_l"][1] = -0.05
    p["rot"]["arm_r"][1] = 0.05
    p["rot"]["head"][2] = 0.08 * math.sin(t * 0.9)


def _gait(p, t, stride, rate, lean, bounce, elbow):
    phase = math.sin(t * rate)
    for side, sign in (("l", 1), ("r", -1)):
        p["rot"][f"leg_{side}"][0] = sign * stride * phase
        p["rot"][f"shin_{side}"][0] = stride * 1.3 * max(0.0, sign * math.cos(t * rate))
        p["rot"][f"arm_{side}"][0] = -sign * stride * 0.85 * phase
        p["rot"][f"forearm_{side}"][0] = -elbow
    p["rot"]["torso"][0] = lean
    p["offset"][2] = bounce * abs(math.cos(t * rate))


def _walking(p, t, u, s):
    _gait(p, t, 0.50, 6.5, 0.04, 0.025, 0.2)


def _running(p, t, u, s):
    _gait(p, t, 0.90, 10.0, 0.22, 0.09, 1.3)


def _jumping(p, t, u, s):
    cycle = (t % 1.1) / 1.1
    air = math.sin(PI * (cycle - 0.25) / 0.75) if cycle > 0.25 else 0.0
    crouch = math.sin(PI * cycle / 0.25) if cycle <= 0.25 else 0.0
    p["offset"][2] = 0.55 * s * air - 0.12 * s * crouch
    for side, sign in (("l", 1), ("r", -1)):
        p["rot"][f"leg_{side}"][0] = -0.5 * crouch - 0.3 * air
        p["rot"][f"shin_{side}"][0] = 0.9 * crouch + 0.6 * air
        p["rot"][f"arm_{side}"][1] = -sign * (0.1 + 2.2 * air)


def _sitting(p, t, u, s, amount=None):
    a = min(1.0, u / 0.25) if amount is None else amount
    for side in ("l", "r"):
        p["rot"][f"leg_{side}"][0] = -PI / 2 * a
        p["rot"][f"shin_{side}"][0] = PI / 2 * a
        p["rot"][f"arm_{side}"][0] = -0.5 * a
        p["rot"][f"forearm_{side}"][0] = -0.4 * a
    p["offset"][2] = -0.34 * s * a
    p["rot"]["head"][0] = 0.12 * a


def _standing(p, t, u, s):
    _idle(p, t, u, s)
    if u < 0.35:
        _sitting(p, t, u, s, amount=1.0 - u / 0.35)


def _talking(p, t, u, s):
    _idle(p, t, u, s)
    p["rot"]["arm_r"][0] = -0.45 - 0.2 * math.sin(t * 3.1)
    p["rot"]["forearm_r"][0] = -0.8 - 0.35 * math.sin(t * 4.3)
    p["rot"]["head"][0] = 0.06 * math.sin(t * 5.0)


def _laughing(p, t, u, s):
    shake = math.sin(t * 13.0)
    p["offset"][2] = 0.03 * abs(shake)
    p["rot"]["torso"][0] = -0.08 + 0.07 * shake
    p["rot"]["head"][0] = -0.2 + 0.08 * shake
    for side in ("l", "r"):
        p["rot"][f"arm_{side}"][0] = -0.35
        p["rot"][f"forearm_{side}"][0] = -1.5
    p["mouth"] = [1.25, 2.4 + 0.8 * abs(shake)]


def _crying(p, t, u, s):
    p["rot"]["torso"][0] = 0.22 + 0.025 * math.sin(t * 11)
    p["rot"]["head"][0] = 0.30
    for side, sign in (("l", 1), ("r", -1)):
        p["rot"][f"arm_{side}"][0] = -1.15
        p["rot"][f"arm_{side}"][1] = sign * 0.25
        p["rot"][f"forearm_{side}"][0] = -1.85


def _waving(p, t, u, s):
    _idle(p, t, u, s)
    p["rot"]["arm_r"][1] = 2.45
    p["rot"]["forearm_r"][1] = 0.45 * math.sin(t * 9)


def _pointing(p, t, u, s):
    _idle(p, t, u, s)
    p["rot"]["arm_r"][0] = -1.50 * min(1.0, u / 0.2)
    p["rot"]["torso"][0] = 0.07


def _dancing(p, t, u, s):
    beat = math.sin(t * 6.0)
    p["offset"][0] = 0.14 * math.sin(t * 3.0)
    p["offset"][2] = 0.07 * abs(beat)
    p["rot"]["torso"][1] = 0.14 * math.sin(t * 3.0)
    p["rot"]["head"][1] = -0.18 * math.sin(t * 3.0)
    p["rot"]["arm_l"][1] = -1.4 - 0.9 * beat
    p["rot"]["arm_r"][1] = 1.4 - 0.9 * beat
    p["rot"]["forearm_l"][0] = p["rot"]["forearm_r"][0] = -0.7
    p["rot"]["leg_l"][1] = -0.2 * max(0.0, beat)
    p["rot"]["leg_r"][1] = 0.2 * max(0.0, -beat)


def _falling(p, t, u, s):
    a = min(1.0, u / 0.55) ** 2
    p["tilt"] = -1.38 * a  # backwards
    p["offset"][2] = 0.16 * s * a
    p["rot"]["arm_l"][1] = -1.9 * a
    p["rot"]["arm_r"][1] = 1.9 * a
    p["rot"]["leg_l"][0] = -0.45 * a
    p["rot"]["leg_r"][0] = -0.2 * a


def _celebrating(p, t, u, s):
    hop = abs(math.sin(t * 5.0))
    p["offset"][2] = 0.22 * s * hop
    p["rot"]["arm_l"][1] = -2.55 - 0.2 * math.sin(t * 10)
    p["rot"]["arm_r"][1] = 2.55 + 0.2 * math.sin(t * 10)
    p["rot"]["shin_l"][0] = p["rot"]["shin_r"][0] = 0.35 * (1 - hop)
    p["rot"]["head"][0] = -0.15


ACTION_FUNCTIONS = {
    "idle": _idle, "walking": _walking, "running": _running, "jumping": _jumping,
    "sitting": _sitting, "standing": _standing, "talking": _talking, "laughing": _laughing,
    "crying": _crying, "waving": _waving, "pointing": _pointing, "dancing": _dancing,
    "falling": _falling, "celebrating": _celebrating,
}


def pose(action: str, emotion: str, t: float, u: float, scale: float = 1.0) -> dict:
    """Pose at time t (seconds since the action began) and progress u (0..1)."""
    result = neutral()
    ACTION_FUNCTIONS[action](result, t, u, scale)
    face_pose(result, emotion)
    return result


def blend(a: dict, b: dict, w: float) -> dict:
    """Linear interpolation from pose a (w=0) to pose b (w=1)."""
    def mix(x, y):
        return x + (y - x) * w

    return {
        "rot": {j: [mix(a["rot"][j][i], b["rot"][j][i]) for i in range(3)] for j in JOINTS},
        "offset": [mix(a["offset"][i], b["offset"][i]) for i in range(3)],
        "tilt": mix(a["tilt"], b["tilt"]),
        "mouth": [mix(a["mouth"][i], b["mouth"][i]) for i in range(2)],
    }
