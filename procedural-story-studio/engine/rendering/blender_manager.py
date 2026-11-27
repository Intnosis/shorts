"""Run Blender as a separate process. The app never imports bpy itself."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

from loguru import logger

from core.config import PROJECT_ROOT, Settings
from core.exceptions import DependencyError, RenderError
from core.task_manager import CancelToken, run_process

SCRIPT = PROJECT_ROOT / "blender_scripts" / "render_scene.py"


def blender_command(settings: Settings) -> list[str]:
    """Command prefix up to the job arguments.

    PSS_BPY_PYTHON may name a Python that has the `bpy` module installed; this is
    an alternative to a Blender executable, mainly for CI.
    """
    if python := os.environ.get("PSS_BPY_PYTHON"):
        return [python, str(SCRIPT), "--"]
    blender = settings.find_tool("blender")
    if not blender:
        raise DependencyError(
            "Blender was not found. Install it and set its path in Settings "
            "(or the PSS_BLENDER_PATH environment variable)."
        )
    return [blender, "--background", "--factory-startup", "--python-exit-code", "1",
            "--python", str(SCRIPT), "--"]


def render_job(
    settings: Settings,
    job_file: Path,
    frames_dir: Path,
    expected: int,
    cancel: CancelToken | None = None,
    on_frames: Callable[[int], None] | None = None,
    still: int | None = None,
    blend_file: Path | None = None,
) -> None:
    """Render all frames (or one still). Existing frames are skipped, so runs resume."""
    frames_dir.mkdir(parents=True, exist_ok=True)
    command = [*blender_command(settings), "--job", str(job_file), "--out", str(frames_dir)]
    if still is not None:
        command += ["--still", str(still)]
    if blend_file:
        command += ["--blend", str(blend_file)]

    def poll() -> None:
        if on_frames:
            on_frames(len(list(frames_dir.glob("frame_*.png"))))

    code, output = run_process(command, cancel, poll)
    log = frames_dir / "blender.log"
    log.write_text(output, encoding="utf-8")
    produced = len(list(frames_dir.glob("frame_*.png")))
    if code != 0 or produced < expected:
        logger.error(output[-3000:])
        tail = "\n".join(output.strip().splitlines()[-8:])
        raise RenderError(
            f"Blender failed ({produced}/{expected} frames, exit code {code}). Full log: {log}\n"
            f"If this is a graphics error, choose the 'cycles' engine in Settings.\n{tail}"
        )
