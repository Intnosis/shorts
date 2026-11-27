"""FFmpeg encoding and FFprobe verification."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

from PIL import Image

from core.config import Settings
from core.exceptions import DependencyError, EncodingError
from core.task_manager import CancelToken, external_env, run_process
from engine.audio.subtitle_generator import Caption, draw_caption

OUTPUT_FPS = 30
FADE = 0.2


def _tool(settings: Settings, name: str) -> str:
    path = settings.find_tool(name)
    if not path:
        raise DependencyError(f"{name} was not found. Install FFmpeg or set its path in Settings.")
    return path


def encode_scene(
    settings: Settings,
    frames: list[Path],
    fps: int,
    output: Path,
    captions: list[Caption],
    start_time: float,
    cancel: CancelToken | None = None,
    still_filter: Callable[[Image.Image], None] | None = None,
) -> None:
    """Pipe frames to FFmpeg, burning captions and adding short fades."""
    if not frames:
        raise EncodingError("There are no frames to encode.")
    duration = len(frames) / fps
    fades = f"fade=t=in:d={FADE},fade=t=out:st={max(0, duration - FADE):.3f}:d={FADE}"
    with Image.open(frames[0]) as first:
        width, height = first.size
    log_path = output.with_suffix(".log")
    command = [
        _tool(settings, "ffmpeg"), "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
        "-r", str(fps), "-i", "-", "-vf", f"{fades},fps={OUTPUT_FPS}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", str(output),
    ]
    with log_path.open("wb") as log:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=log,
                                   env=external_env())
        assert process.stdin
        try:
            for number, frame in enumerate(frames):
                if cancel:
                    cancel.check()
                with Image.open(frame) as source:
                    image = source.convert("RGB")
                time = start_time + number / fps
                for caption in captions:
                    if caption.start <= time < caption.end:
                        draw_caption(image, caption.text)
                process.stdin.write(image.tobytes())
            process.stdin.close()
            code = process.wait()
        except BrokenPipeError:
            code = process.wait()
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    if code != 0:
        raise EncodingError(f"FFmpeg failed: {log_path.read_text(errors='replace')[-600:]}")


def join_with_audio(
    settings: Settings, clips: list[Path], audio: Path | None, output: Path,
    cancel: CancelToken | None = None,
) -> None:
    """Concatenate scene clips and mux the master audio track."""
    listing = output.with_suffix(".txt")
    quoted = (str(c.resolve()).replace("'", "'\\''") for c in clips)
    listing.write_text("".join(f"file '{q}'\n" for q in quoted), encoding="utf-8")
    command = [_tool(settings, "ffmpeg"), "-y", "-loglevel", "error",
               "-f", "concat", "-safe", "0", "-i", str(listing)]
    if audio:
        command += ["-i", str(audio), "-c:a", "aac", "-b:a", "160k", "-shortest"]
    command += ["-c:v", "copy", "-movflags", "+faststart", str(output)]
    code, log = run_process(command, cancel)
    listing.unlink(missing_ok=True)
    if code != 0:
        raise EncodingError(f"FFmpeg could not assemble the video: {log[-600:]}")


def verify_video(
    settings: Settings, path: Path, width: int, height: int, duration: float, audio: bool
) -> dict:
    """Check the finished file with FFprobe and return its measured properties."""
    command = [_tool(settings, "ffprobe"), "-v", "error", "-print_format", "json",
               "-show_streams", "-show_format", str(path)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=60,
                            env=external_env())
    if result.returncode != 0:
        raise EncodingError(f"FFprobe cannot read {path.name}: {result.stderr[-300:]}")
    data = json.loads(result.stdout)
    streams = {s["codec_type"]: s for s in data["streams"]}
    video = streams.get("video")
    measured = float(data["format"]["duration"])
    problems = []
    if not video or video["codec_name"] != "h264":
        problems.append("no H.264 video stream")
    elif (video["width"], video["height"]) != (width, height):
        problems.append(f"size is {video['width']}x{video['height']}, expected {width}x{height}")
    if audio and streams.get("audio", {}).get("codec_name") != "aac":
        problems.append("no AAC audio stream")
    if abs(measured - duration) > max(0.5, duration * 0.03):
        problems.append(f"duration is {measured:.2f}s, expected {duration:.2f}s")
    if problems:
        raise EncodingError(f"Verification failed for {path.name}: {'; '.join(problems)}")
    return {"width": video["width"], "height": video["height"], "duration": measured,
            "video_codec": video["codec_name"], "audio_codec": "aac" if audio else None}
