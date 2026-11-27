"""Describe a blocky character as bones and boxes (no Blender needed).

The character stands at the origin, faces -Y, and its left side is +X.
"""

from __future__ import annotations

from engine.models import Character

DARK = (0.015, 0.012, 0.012)
WHITE = (0.9, 0.9, 0.9)


def build_rig(character: Character) -> dict:
    """Return {'bones': [...], 'parts': [...]} in metres."""
    look = character.appearance
    s = character.body.height / 1.8
    w = s * character.body.width
    hip, chest, neck = 0.75 * s, 1.15 * s, 1.30 * s
    elbow, knee = 0.99 * s, 0.39 * s
    head = 0.46 * s
    head_z = neck + head / 2
    front = -head / 2

    bones = [
        {"name": "torso", "head": (0, 0, hip), "parent": None},
        {"name": "head", "head": (0, 0, neck), "parent": "torso"},
        {"name": "mouth", "head": (0, front, neck + 0.12 * s), "parent": "head"},
    ]
    parts: list[dict] = []

    def box(name, bone, center, size, color):
        parts.append({"name": name, "bone": bone, "center": center, "size": size, "color": color})

    box("torso", "torso", (0, 0, (hip + neck) / 2), (0.52 * w, 0.30 * s, neck - hip), look.shirt)
    box("head", "head", (0, 0, head_z), (head, head, head), look.skin)

    for side, x in (("l", 1), ("r", -1)):
        arm_x, leg_x = x * 0.35 * w, x * 0.135 * w
        bones += [
            {"name": f"arm_{side}", "head": (arm_x, 0, neck - 0.07 * s), "parent": "torso"},
            {"name": f"forearm_{side}", "head": (arm_x, 0, elbow), "parent": f"arm_{side}"},
            {"name": f"leg_{side}", "head": (leg_x, 0, hip), "parent": None},
            {"name": f"shin_{side}", "head": (leg_x, 0, knee), "parent": f"leg_{side}"},
            {"name": f"brow_{side}", "head": (x * 0.105 * s, front, head_z + 0.12 * s),
             "parent": "head"},
        ]
        box(f"upper_arm_{side}", f"arm_{side}", (arm_x, 0, (neck + elbow) / 2),
            (0.17 * w, 0.18 * s, neck - elbow), look.shirt)
        box(f"forearm_{side}", f"forearm_{side}", (arm_x, 0, elbow - 0.135 * s),
            (0.15 * w, 0.16 * s, 0.27 * s), look.skin)
        box(f"thigh_{side}", f"leg_{side}", (leg_x, 0, (hip + knee) / 2),
            (0.23 * w, 0.24 * s, hip - knee), look.pants)
        box(f"shin_{side}", f"shin_{side}", (leg_x, 0, (knee + 0.1 * s) / 2),
            (0.21 * w, 0.22 * s, knee - 0.1 * s), look.pants)
        box(f"shoe_{side}", f"shin_{side}", (leg_x, -0.04 * s, 0.05 * s),
            (0.23 * w, 0.32 * s, 0.10 * s), look.shoes)
        eye_x = x * 0.105 * s
        box(f"eye_white_{side}", "head", (eye_x, front - 0.004, head_z + 0.04 * s),
            (0.10 * s, 0.01, 0.09 * s), WHITE)
        box(f"pupil_{side}", "head", (eye_x, front - 0.011, head_z + 0.035 * s),
            (0.05 * s, 0.01, 0.06 * s), DARK)
        box(f"brow_{side}", f"brow_{side}", (eye_x, front - 0.014, head_z + 0.12 * s),
            (0.12 * s, 0.012, 0.025 * s), DARK)

    box("mouth", "mouth", (0, front - 0.008, neck + 0.12 * s),
        (0.17 * s, 0.014, 0.035 * s), (0.18, 0.015, 0.015))

    top = neck + head
    box("hair_top", "head", (0, 0.01, top + 0.03 * s), (head * 1.06, head * 1.06, 0.09 * s),
        look.hair)
    box("hair_back", "head", (0, head / 2 + 0.02 * s, head_z + 0.06 * s),
        (head * 1.06, 0.06 * s, head * 0.8), look.hair)
    if look.hair_style == "spiky":
        for i, x in enumerate((-0.15, -0.05, 0.05, 0.15)):
            box(f"spike_{i}", "head", (x * s, -0.03 * s, top + (0.11 + 0.03 * (i % 2)) * s),
                (0.07 * s, 0.14 * s, 0.10 * s), look.hair)
    elif look.hair_style == "long":
        for side, x in (("l", 1), ("r", -1)):
            box(f"hair_side_{side}", "head", (x * head * 0.54, 0.04 * s, head_z - 0.05 * s),
                (0.06 * s, head * 0.8, head * 1.1), look.hair)
    elif look.hair_style == "cap":
        box("cap", "head", (0, 0, top + 0.09 * s), (head * 1.1, head * 1.1, 0.10 * s), look.pants)
        box("cap_brim", "head", (0, front - 0.09 * s, top + 0.06 * s),
            (head * 0.8, 0.20 * s, 0.03 * s), look.pants)
    elif look.hair_style == "bun":
        box("bun", "head", (0, 0.10 * s, top + 0.14 * s), (0.18 * s,) * 3, look.hair)

    chest_front = -0.15 * s
    if look.accessory == "backpack":
        box("backpack", "torso", (0, 0.24 * s, chest), (0.40 * w, 0.17 * s, 0.40 * s),
            (0.45, 0.12, 0.03))
    elif look.accessory == "tie":
        box("tie", "torso", (0, chest_front - 0.01, 1.08 * s), (0.08 * s, 0.015, 0.36 * s),
            (0.6, 0.03, 0.03))
    elif look.accessory == "bow":
        box("bow", "head", (0.16 * s, front * 0.4, top + 0.10 * s),
            (0.18 * s, 0.08 * s, 0.09 * s), (0.9, 0.15, 0.4))
    elif look.accessory == "glasses":
        for side, x in (("l", 1), ("r", -1)):
            for edge, dz in (("top", 0.095), ("bottom", -0.015)):
                box(f"glasses_{edge}_{side}", "head",
                    (x * 0.105 * s, front - 0.022, head_z + dz * s),
                    (0.14 * s, 0.01, 0.015 * s), DARK)
        box("glasses_bridge", "head", (0, front - 0.022, head_z + 0.06 * s),
            (0.07 * s, 0.01, 0.015 * s), DARK)

    return {"bones": bones, "parts": parts, "scale": s}
