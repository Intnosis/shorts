"""Blender entry point.

blender --background --python render_scene.py -- --job job.json --out frames/
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from create_animation import animate_character  # noqa: E402
from create_camera import create_camera  # noqa: E402
from create_character import create_character  # noqa: E402
from create_environment import create_environment  # noqa: E402


def set_engine(scene, engine: str, samples: int) -> None:
    available = {e.identifier for e in
                 bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    if engine == "cycles":
        scene.render.engine = "CYCLES"
        scene.cycles.samples = samples
        scene.cycles.use_denoising = bool(getattr(bpy.app.build_options, "openimagedenoise", False))
        scene.cycles.max_bounces = 4
        scene.render.use_persistent_data = True  # reuse scene data between frames
        use_gpu(scene)
    elif engine == "workbench":
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
    else:
        # The identifier differs between Blender versions.
        name = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available else "BLENDER_EEVEE"
        scene.render.engine = name
        scene.eevee.taa_render_samples = samples


def use_gpu(scene) -> None:
    """Enable a GPU for Cycles only if one is actually detected."""
    try:
        preferences = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        print("PSS device: CPU")
        return
    for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            preferences.compute_device_type = backend
        except TypeError:
            continue
        preferences.get_devices()
        devices = [d for d in preferences.devices if d.type == backend]
        if devices:
            for device in preferences.devices:
                device.use = device.type == backend
            scene.cycles.device = "GPU"
            print(f"PSS device: {backend} {[d.name for d in devices]}")
            return
    preferences.compute_device_type = "NONE"
    print("PSS device: CPU")


def build(job: dict):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    settings = job["render"]
    create_environment(job["environment"])
    for character in job["characters"]:
        animate_character(create_character(character), character["frames"])
    create_camera(job["camera"])
    scene.frame_start = 1
    scene.frame_end = len(job["camera"])
    scene.render.fps = settings["fps"]
    scene.render.resolution_x = settings["width"]
    scene.render.resolution_y = settings["height"]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    set_engine(scene, settings["engine"], settings["samples"])
    return scene


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--job", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--still", type=int, help="render only this zero-based frame")
    parser.add_argument("--blend", type=Path, help="also save the .blend file")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])

    job = json.loads(args.job.read_text(encoding="utf-8"))
    scene = build(job)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()), check_existing=False)
    numbers = [args.still + 1] if args.still is not None else range(1, scene.frame_end + 1)
    for number in numbers:
        target = args.out / f"frame_{number:05d}.png"
        if target.exists():
            continue
        scene.frame_set(number)
        temporary = args.out / f"tmp_{number:05d}.png"
        scene.render.filepath = str(temporary.resolve())
        bpy.ops.render.render(write_still=True)
        temporary.replace(target)  # only complete frames get the final name


if __name__ == "__main__":
    main()
