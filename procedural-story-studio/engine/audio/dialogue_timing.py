"""Generate speech first, then fit scene lengths around it so nothing overlaps."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from pydantic import BaseModel

from core.config import Settings
from core.task_manager import CancelToken
from engine.audio.audio_manager import load_mono
from engine.audio.tts_engine import select_engine, synthesize
from engine.characters.character_generator import NARRATOR_VOICE
from engine.models import AudioClip, Scene, Story

LEAD = 0.35
GAP = 0.25
TAIL = 0.55


class SceneTiming(BaseModel):
    scene_id: str
    start: float
    duration: float
    clips: list[AudioClip]


def schedule(scene: Scene, speech: list[float], fps: int) -> tuple[float, list[float]]:
    """Return (scene duration, start of each line), duration snapped to whole frames."""
    starts, cursor = [], LEAD
    for length in speech:
        starts.append(cursor)
        cursor += length + GAP
    needed = cursor - GAP + TAIL if speech else 0.0
    return round(max(scene.duration, needed) * fps) / fps, starts


def build_timeline(
    story: Story,
    audio_dir: Path,
    settings: Settings,
    fps: int,
    cancel: CancelToken | None = None,
    on_line: Callable[[int, int], None] | None = None,
) -> list[SceneTiming]:
    engine = select_engine(settings) if story.output.voice else "silent"
    total = sum(len(s.dialogue) for s in story.scenes)
    done = 0
    clock = 0.0
    timeline = []
    for scene in story.scenes:
        paths, lengths = [], []
        for number, line in enumerate(scene.dialogue):
            if cancel:
                cancel.check()
            voice = (NARRATOR_VOICE if line.speaker_id == "narrator"
                     else story.character(line.speaker_id).voice)
            path = audio_dir / f"{scene.scene_id}_line{number:02d}.wav"
            synthesize(line.text, voice, path, settings, engine)
            paths.append(path)
            lengths.append(len(load_mono(path)) / 44100)
            done += 1
            if on_line:
                on_line(done, total)
        duration, starts = schedule(scene, lengths, fps)
        clips = [
            AudioClip(audio_id=f"{scene.scene_id}_{i}", speaker_id=line.speaker_id,
                      text=line.text, start=clock + start, duration=length, file_path=str(path))
            for i, (line, start, length, path) in enumerate(
                zip(scene.dialogue, starts, lengths, paths, strict=True))
        ]
        timeline.append(SceneTiming(scene_id=scene.scene_id, start=clock, duration=duration,
                                    clips=clips))
        clock += duration
    return timeline
