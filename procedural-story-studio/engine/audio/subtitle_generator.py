"""Captions from the real script and measured audio lengths.

Caption chunks within a line are timed in proportion to their length, which is
an estimate: neither engine is asked for word-level timestamps.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from engine.audio.dialogue_timing import SceneTiming
from engine.models import Story


@dataclass(frozen=True)
class Caption:
    start: float
    end: float
    text: str


def split_text(text: str, limit: int = 42) -> list[str]:
    chunks: list[str] = []
    current = ""
    for word in text.split():
        if current and len(current) + len(word) + 1 > limit:
            chunks.append(current)
            current = word
        else:
            current = f"{current} {word}".strip()
    return [*chunks, current] if current else chunks


def build_captions(story: Story, timeline: list[SceneTiming]) -> list[Caption]:
    captions = []
    for timing in timeline:
        for clip in timing.clips:
            chunks = split_text(clip.text)
            total = sum(len(c) for c in chunks)
            speaker = ("" if clip.speaker_id == "narrator"
                       else f"{story.character(clip.speaker_id).name}: ")
            clock = clip.start
            for index, chunk in enumerate(chunks):
                length = clip.duration * len(chunk) / total
                text = (speaker if index == 0 else "") + chunk
                captions.append(Caption(clock, clock + length, text))
                clock += length
    return captions


def _stamp(seconds: float) -> str:
    millis = round(seconds * 1000)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def write_srt(captions: list[Caption], path: Path) -> None:
    blocks = [f"{i}\n{_stamp(c.start)} --> {_stamp(c.end)}\n{c.text}\n"
              for i, c in enumerate(captions, 1)]
    path.write_text("\n".join(blocks), encoding="utf-8")


@lru_cache(maxsize=8)
def _font(size: int):
    for name in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def draw_caption(image: Image.Image, text: str) -> None:
    """Draw outlined text inside the lower safe area of a vertical or wide frame."""
    width, height = image.size
    size = max(12, round(min(width, height) * 0.052))
    draw = ImageDraw.Draw(image)
    font = _font(size)
    lines: list[str] = []
    for word in text.split():
        trial = f"{lines[-1]} {word}" if lines else word
        if lines and draw.textlength(trial, font=font) <= width * 0.84:
            lines[-1] = trial
        else:
            lines.append(word)
    y = height * (0.76 if height > width else 0.84) - len(lines) * size * 0.6
    for line in lines:
        draw.text((width / 2, y), line, font=font, anchor="mt", fill=(255, 255, 255),
                  stroke_width=max(1, size // 9), stroke_fill=(0, 0, 0))
        y += size * 1.22
