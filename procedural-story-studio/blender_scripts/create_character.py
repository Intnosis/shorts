"""Build a rigged blocky character from a rig description."""

from utilities.geometry import add_skinned_box
from utilities.rigging import create_armature, skin


def create_character(character: dict):
    rig = create_armature(character["id"], character["rig"]["bones"])
    rig.rotation_mode = "XYZ"
    for part in character["rig"]["parts"]:
        # Bevel only the larger blocks; small face details stay crisp.
        bevel = 0.025 if min(part["size"]) > 0.12 else 0.0
        obj = add_skinned_box(f"{character['id']}_{part['name']}", part["center"],
                              part["size"], part["color"], bevel)
        skin(obj, rig, part["bone"])
    return rig
