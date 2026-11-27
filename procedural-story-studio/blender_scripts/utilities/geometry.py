"""Primitive meshes without bpy.ops, with instancing of shared mesh data."""

import math

import bpy
from utilities.materials import material

_meshes: dict = {}


def _unit(shape: str):
    """Vertices and faces of a unit primitive centred on the origin."""
    if shape == "box":
        v = [(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return v, f
    n = 12
    ring = [(0.5 * math.cos(2 * math.pi * i / n), 0.5 * math.sin(2 * math.pi * i / n))
            for i in range(n)]
    if shape == "cylinder":
        v = [(x, y, -0.5) for x, y in ring] + [(x, y, 0.5) for x, y in ring]
        f = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        return v, f + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    if shape == "cone":
        v = [(x, y, -0.5) for x, y in ring] + [(0, 0, 0.5)]
        f = [(i, (i + 1) % n, n) for i in range(n)]
        return v, f + [tuple(range(n - 1, -1, -1))]
    rings = 6
    v = [(0, 0, -0.5)]
    for j in range(1, rings):
        phi = math.pi * j / rings - math.pi / 2
        v += [(x * math.cos(phi), y * math.cos(phi), 0.5 * math.sin(phi)) for x, y in ring]
    v.append((0, 0, 0.5))
    top = len(v) - 1
    f = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for j in range(rings - 2):
        a, b = 1 + j * n, 1 + (j + 1) * n
        f += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    last = 1 + (rings - 2) * n
    return v, f + [(last + i, last + (i + 1) % n, top) for i in range(n)]


def add_instance(name, shape, center, size, color, emission=0.0):
    """Environment object: mesh data is shared between equal shape and colour."""
    mat = material(color, emission)
    key = (shape, mat.name)
    if key not in _meshes:
        mesh = bpy.data.meshes.new(f"{shape}_{mat.name}")
        vertices, faces = _unit(shape)
        mesh.from_pydata(vertices, [], faces)
        mesh.materials.append(mat)
        _meshes[key] = mesh
    obj = bpy.data.objects.new(name, _meshes[key])
    obj.location = center
    obj.scale = size
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_skinned_box(name, center, size, color, bevel=0.0):
    """Character part with vertices in world position, ready for rigid skinning."""
    vertices, faces = _unit("box")
    placed = [tuple(center[i] + v[i] * size[i] for i in range(3)) for v in vertices]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(placed, [], faces)
    mesh.materials.append(material(color))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if bevel:
        modifier = obj.modifiers.new("bevel", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
    return obj
