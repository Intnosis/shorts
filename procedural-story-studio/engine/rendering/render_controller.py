"""Build a self-contained JSON job per scene for Blender to execute."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from pydantic import BaseModel

from core.config import PROJECT_ROOT
from engine.animation.animation_controller import character_frames, stage_positions
from engine.audio.dialogue_timing import SceneTiming
from engine.camera.camera_controller import plan_camera
from engine.characters.body_generator import build_rig
from engine.models import Scene, Story
from engine.world.world_generator import generate_environment


class Quality(BaseModel):
    name: str
    short_side: int
    fps: int
    samples: int

    def size(self, orientation: str) -> tuple[int, int]:
        long_side = round(self.short_side * 16 / 9 / 2) * 2
        if orientation == "vertical":
            return self.short_side, long_side
        return long_side, self.short_side


def load_quality(name: str) -> Quality:
    path = PROJECT_ROOT / "data" / "presets" / "video_presets.json"
    presets = json.loads(path.read_text(encoding="utf-8"))
    if name not in presets:
        raise ValueError(f"Unknown quality '{name}'. Choose from {', '.join(presets)}.")
    return Quality(name=name, **presets[name])


def build_scene_job(
    story: Story, scene: Scene, timing: SceneTiming, quality: Quality, engine: str
) -> dict:
    width, height = quality.size(story.output.orientation)
    homes = stage_positions(len(scene.characters), story.output.orientation)
    characters, all_frames, heights = [], [], []
    for index, character_id in enumerate(scene.characters):
        character = story.character(character_id)
        home = homes[index]
        facing = -0.55 * home[0] if len(homes) > 1 else 0.0  # turn slightly inwards
        speaking = [(c.start - timing.start, c.start - timing.start + c.duration)
                    for c in timing.clips if c.speaker_id == character_id]
        rig = build_rig(character)
        frames = character_frames(
            [a for a in scene.actions if a.character_id == character_id],
            timing.duration, quality.fps, home, facing, rig["scale"], speaking)
        characters.append({"id": character_id, "name": character.name, "rig": rig,
                           "frames": frames})
        all_frames.append(frames)
        heights.append(character.body.height)

    speakers = [d.speaker_id for d in scene.dialogue if d.speaker_id in scene.characters]
    focus = scene.characters.index(speakers[0]) if speakers else 0
    return {
        "scene_id": scene.scene_id,
        "render": {"width": width, "height": height, "fps": quality.fps,
                   "samples": quality.samples, "engine": engine},
        "environment": generate_environment(scene.location, scene.seed, scene.time_of_day),
        "characters": characters,
        "camera": plan_camera(scene.shot, all_frames, heights, width / height, focus),
    }


def job_hash(job: dict) -> str:
    """Changes whenever the job or the Blender scripts change, invalidating the cache."""
    digest = hashlib.sha256(json.dumps(job, sort_keys=True).encode())
    for script in sorted((PROJECT_ROOT / "blender_scripts").rglob("*.py")):
        digest.update(script.read_bytes())
    return digest.hexdigest()[:16]


def write_job(job: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(job), encoding="utf-8")
