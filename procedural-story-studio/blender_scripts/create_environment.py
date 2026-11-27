"""Instantiate environment primitives, sky and lights."""

import bpy
from mathutils import Vector
from utilities.geometry import add_instance


def create_environment(environment: dict) -> None:
    for index, item in enumerate(environment["objects"]):
        add_instance(f"env_{index}", item["shape"], item["center"], item["size"],
                     item["color"], item["emission"])

    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value = (*environment["sky"], 1.0)
    background.inputs["Strength"].default_value = 0.65
    world.color = environment["sky"]

    for index, spec in enumerate(environment["lights"]):
        data = bpy.data.lights.new(f"light_{index}", spec["type"])
        data.color = spec["color"]
        data.energy = spec["energy"]
        light = bpy.data.objects.new(data.name, data)
        bpy.context.scene.collection.objects.link(light)
        if spec["type"] == "SUN":
            direction = Vector(spec["direction"])
        else:
            data.size = spec["size"]
            light.location = spec["position"]
            direction = Vector((0.0, 0.0, 1.0)) - Vector(spec["position"])
        light.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
