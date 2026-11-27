"""The whole pipeline: speech -> jobs -> frames -> audio mix -> MP4 -> verification."""

from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

from core.config import Settings
from core.event_bus import EventBus, Progress
from core.exceptions import RenderError
from core.task_manager import CancelToken
from engine.audio.audio_manager import Mixer, load_mono, save
from engine.audio.dialogue_timing import SceneTiming, build_timeline
from engine.audio.sound_effects import effect, music
from engine.audio.subtitle_generator import build_captions, write_srt
from engine.models import Story
from engine.rendering import encoder
from engine.rendering.blender_manager import render_job
from engine.rendering.render_controller import (
    Quality,
    build_scene_job,
    job_hash,
    load_quality,
    write_job,
)


def mix_audio(story: Story, timeline: list[SceneTiming], output: Path) -> None:
    total = sum(t.duration for t in timeline)
    mixer = Mixer(total)
    for scene, timing in zip(story.scenes, timeline, strict=True):
        speaking = bool(story.output.voice and timing.clips)
        if story.output.voice:
            for clip in timing.clips:
                mixer.add(load_mono(Path(clip.file_path)), clip.start, 0.95)
        if story.output.music:
            mixer.add(music(scene.mood, timing.duration), timing.start,
                      0.07 if speaking else 0.14)
        if story.output.sound_effects:
            for index, name in enumerate(scene.sound_effects):
                offset = min(index * 1.2, max(0.0, timing.duration - 1.0))
                mixer.add(effect(name, scene.seed), timing.start + offset, 0.22)
    save(output, mixer.result())


def _check_space(path: Path, settings: Settings) -> None:
    free = shutil.disk_usage(path).free / 1e9
    if free < settings.min_free_gb:
        raise RenderError(f"Only {free:.1f} GB free; at least {settings.min_free_gb} GB needed.")


def export_video(
    story: Story,
    project_dir: Path,
    settings: Settings,
    quality_name: str = "preview",
    output: Path | None = None,
    events: EventBus | None = None,
    cancel: CancelToken | None = None,
    overwrite: bool = False,
) -> Path:
    """Render the story to a verified MP4. Finished frames are cached and reused."""
    events = events or EventBus()
    cancel = cancel or CancelToken()
    quality: Quality = load_quality(quality_name)
    output = output or project_dir / "output" / f"{story.story_id}_{quality.name}.mp4"
    if output.exists() and not overwrite:
        raise RenderError(f"{output} already exists. Choose another name or allow overwriting.")
    output.parent.mkdir(parents=True, exist_ok=True)
    work = project_dir / "work" / quality.name
    work.mkdir(parents=True, exist_ok=True)
    _check_space(work, settings)

    events.publish(Progress("audio", "Generating speech", 0.0))
    timeline = build_timeline(
        story, work / "audio", settings, quality.fps, cancel,
        lambda done, total: events.publish(
            Progress("audio", f"Speech line {done}/{total}", 0.1 * done / total)))

    jobs = [build_scene_job(story, scene, timing, quality, settings.render_engine)
            for scene, timing in zip(story.scenes, timeline, strict=True)]
    total_frames = sum(len(j["camera"]) for j in jobs)
    finished, rendered = 0, 0
    started = time.monotonic()
    frame_sets: list[list[Path]] = []

    for number, job in enumerate(jobs, 1):
        cancel.check()
        _check_space(work, settings)
        scene_dir = work / job["scene_id"]
        frames_dir = scene_dir / job_hash(job)
        if scene_dir.exists():  # drop frames from older versions of this scene
            for old in scene_dir.iterdir():
                if old.is_dir() and old != frames_dir:
                    shutil.rmtree(old)
        expected = len(job["camera"])
        cached = len(list(frames_dir.glob("frame_*.png")))

        def report(done: int, number=number, base=finished, cached=cached,
                   expected=expected, earlier=rendered) -> None:
            new = earlier + max(0, done - cached)
            overall = base + done
            eta = None
            if new > 2:
                eta = (time.monotonic() - started) / new * (total_frames - overall)
            events.publish(Progress(
                "render", f"Scene {number}/{len(jobs)}: frame {done}/{expected}",
                0.1 + 0.8 * overall / total_frames, eta))

        report(cached)
        if cached < expected:
            job_file = scene_dir / "job.json"
            write_job(job, job_file)
            render_job(settings, job_file, frames_dir, expected, cancel, report,
                       blend_file=scene_dir / "scene.blend")
        rendered += expected - cached
        finished += expected
        frame_sets.append(sorted(frames_dir.glob("frame_*.png"))[:expected])

    captions = build_captions(story, timeline)
    write_srt(captions, output.with_suffix(".srt"))
    clips = []
    for number, (frames, timing) in enumerate(zip(frame_sets, timeline, strict=True), 1):
        events.publish(Progress("encode", f"Encoding scene {number}/{len(jobs)}",
                                0.9 + 0.07 * number / len(jobs)))
        clip = work / f"{timing.scene_id}.mp4"
        encoder.encode_scene(settings, frames, quality.fps, clip,
                             captions if story.output.subtitles else [], timing.start, cancel)
        clips.append(clip)

    has_audio = story.output.voice or story.output.music or story.output.sound_effects
    master = None
    if has_audio:
        master = work / "master.wav"
        mix_audio(story, timeline, master)

    events.publish(Progress("assemble", "Assembling and verifying", 0.98))
    partial = output.with_name(f"{output.stem}.partial.mp4")
    encoder.join_with_audio(settings, clips, master, partial, cancel)
    width, height = quality.size(story.output.orientation)
    info = encoder.verify_video(settings, partial, width, height,
                                sum(t.duration for t in timeline), has_audio)
    partial.replace(output)
    output.with_suffix(".json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    events.publish(Progress("done", f"Saved {output}", 1.0, 0.0))
    return output


def preview_still(
    story: Story, scene_index: int, project_dir: Path, settings: Settings,
    cancel: CancelToken | None = None,
) -> Path:
    """Render the middle frame of one scene quickly, without generating speech."""
    quality = load_quality("draft")
    scene = story.scenes[scene_index]
    timing = SceneTiming(scene_id=scene.scene_id, start=0.0, duration=scene.duration, clips=[])
    job = build_scene_job(story, scene, timing, quality, settings.render_engine)
    folder = project_dir / "work" / "stills" / scene.scene_id / job_hash(job)
    frame = len(job["camera"]) // 2
    target = folder / f"frame_{frame + 1:05d}.png"
    if not target.exists():
        write_job(job, folder / "job.json")
        render_job(settings, folder / "job.json", folder, 1, cancel, still=frame)
    return target
