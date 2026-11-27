"""Cached flat materials, reused across objects."""

import bpy

_cache: dict = {}


def material(color, emission: float = 0.0):
    key = (tuple(round(c, 3) for c in color), emission)
    if key not in _cache:
        mat = bpy.data.materials.new(f"mat_{len(_cache)}")
        mat.use_nodes = True
        shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        rgba = (*color, 1.0)
        shader.inputs["Base Color"].default_value = rgba
        shader.inputs["Roughness"].default_value = 0.75
        if emission:
            socket = "Emission Color" if "Emission Color" in shader.inputs else "Emission"
            shader.inputs[socket].default_value = rgba
            shader.inputs["Emission Strength"].default_value = emission
        mat.diffuse_color = rgba  # used by the Workbench engine
        _cache[key] = mat
    return _cache[key]
