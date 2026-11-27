"""Write keyframes for the character root and bones."""

from mathutils import Matrix, Vector


def animate_character(rig, frames: list) -> None:
    for number, state in enumerate(frames, 1):
        turn = Matrix.Rotation(state["heading"], 3, "Z")
        offset = turn @ Vector(state["offset"])
        rig.location = Vector(state["position"]) + offset
        rig.rotation_euler = (state["tilt"], 0.0, state["heading"])
        rig.keyframe_insert("location", frame=number)
        rig.keyframe_insert("rotation_euler", frame=number)
        for name, (rx, ry, rz) in state["rot"].items():
            bone = rig.pose.bones[name]
            if name == "mouth":
                width, height = state["mouth"]
                bone.scale = (width, height, 1.0)  # bone Y is world Z
                bone.keyframe_insert("scale", frame=number)
                continue
            bone.rotation_euler = (rx, rz, -ry)  # world axes -> bone axes
            bone.keyframe_insert("rotation_euler", frame=number)
