"""Armature creation and rigid skinning."""

import bpy

BONE_LENGTH = 0.1


def create_armature(name: str, bones: list):
    """All bones point up (+Z), so local axes are X=X, Y=Z, Z=-Y for every bone."""
    data = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    created = {}
    for spec in bones:
        bone = data.edit_bones.new(spec["name"])
        bone.head = spec["head"]
        bone.tail = (spec["head"][0], spec["head"][1], spec["head"][2] + BONE_LENGTH)
        bone.roll = 0.0
        created[spec["name"]] = bone
    for spec in bones:
        if spec["parent"]:
            created[spec["name"]].parent = created[spec["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pose_bone in rig.pose.bones:
        pose_bone.rotation_mode = "XYZ"
    return rig


def skin(obj, rig, bone: str) -> None:
    """Bind a whole part to one bone."""
    group = obj.vertex_groups.new(name=bone)
    group.add(range(len(obj.data.vertices)), 1.0, "REPLACE")
    modifier = obj.modifiers.new("armature", "ARMATURE")
    modifier.object = rig
    obj.parent = rig
