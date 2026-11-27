"""Pipeline tests. Rendering is replaced with solid frames so Blender is not needed."""

import pytest
from PIL import Image

from core.event_bus import EventBus
from core.exceptions import CancelledError, DependencyError, RenderError
from core.task_manager import CancelToken, run_process
from engine.project_store import ProjectStore
from engine.rendering import export_manager
from engine.rendering.blender_manager import blender_command
from engine.rendering.render_controller import load_quality


def fake_render(settings, job_file, frames_dir, expected, cancel=None, on_frames=None,
                still=None, blend_file=None):
    frames_dir.mkdir(parents=True, exist_ok=True)
    quality = load_quality("draft")
    image = Image.new("RGB", quality.size("vertical"), (40, 90, 140))
    for number in range(1, expected + 1):
        image.save(frames_dir / f"frame_{number:05d}.png")


def test_projects_save_reload_and_backup(story, tmp_path):
    store = ProjectStore(tmp_path)
    first, second = store.create(story), store.create(story)
    assert first != second and len(store.list()) == 2
    story.title = "Renamed"
    store.save(first, story)
    assert store.load(first).title == "Renamed"
    assert (store.folder(first) / "story.backup.json").exists()
    store.delete(first)
    assert [r["id"] for r in store.list()] == [second]


def test_full_export_with_cache_and_overwrite_guard(story, settings, tmp_path, monkeypatch):
    if not settings.find_tool("ffmpeg") or not settings.find_tool("ffprobe"):
        pytest.skip("FFmpeg not installed")
    calls = []
    monkeypatch.setattr(export_manager, "render_job",
                        lambda *a, **k: (calls.append(1), fake_render(*a, **k)))
    seen = []
    events = EventBus()
    events.subscribe(seen.append)
    video = export_manager.export_video(story, tmp_path, settings, "draft", events=events)
    assert video.stat().st_size > 1000
    assert video.with_suffix(".srt").exists()
    assert seen[-1].fraction == 1.0
    assert len(calls) == len(story.scenes)
    with pytest.raises(RenderError, match="already exists"):
        export_manager.export_video(story, tmp_path, settings, "draft")
    export_manager.export_video(story, tmp_path, settings, "draft", overwrite=True)
    assert len(calls) == len(story.scenes)  # second run came from the cache


def test_cancel_before_start(story, settings, tmp_path):
    token = CancelToken()
    token.cancel()
    with pytest.raises(CancelledError):
        export_manager.export_video(story, tmp_path, settings, "draft", cancel=token)


def test_cancel_kills_process():
    import sys
    token = CancelToken()
    with pytest.raises(CancelledError):
        run_process([sys.executable, "-c", "import time; time.sleep(30)"], token,
                    on_poll=token.cancel)


def test_missing_blender_message(settings, monkeypatch):
    monkeypatch.delenv("PSS_BPY_PYTHON", raising=False)
    settings.blender_path = "/does/not/exist"
    with pytest.raises(DependencyError, match="Blender"):
        blender_command(settings)
