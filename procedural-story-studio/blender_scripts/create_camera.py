"""Create and animate the camera."""

import bpy
from mathutils import Euler, Vector


def create_camera(keys: list) -> None:
    data = bpy.data.cameras.new("camera")
    data.sensor_fit = "AUTO"
    data.sensor_width = 36.0
    camera = bpy.data.objects.new("camera", data)
    bpy.context.scene.collection.objects.link(camera)
    bpy.context.scene.camera = camera
    previous = None
    for number, key in enumerate(keys, 1):
        camera.location = key["position"]
        direction = Vector(key["target"]) - Vector(key["position"])
        euler = direction.to_track_quat("-Z", "Y").to_euler("XYZ", previous or Euler())
        camera.rotation_euler = euler
        previous = euler
        data.lens = key["lens"]
        camera.keyframe_insert("location", frame=number)
        camera.keyframe_insert("rotation_euler", frame=number)
        data.keyframe_insert("lens", frame=number)
