"""Local speech synthesis: Piper, eSpeak NG, or silence. No cloud services."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from loguru import logger

from core.config import Settings
from core.constants import SAMPLE_RATE
from core.exceptions import AudioError, DependencyError
from core.task_manager import external_env
from engine.audio.audio_manager import save
from engine.models import VoiceProfile


def estimate_duration(text: str, words_per_minute: int = 160) -> float:
    return max(0.9, len(text.split()) * 60 / words_per_minute + 0.25)


def piper_command() -> list[str] | None:
    if found := shutil.which("piper"):
        return [found]
    if not getattr(sys, "frozen", False) and importlib.util.find_spec("piper"):
        return [sys.executable, "-m", "piper"]
    return None


def espeak_command() -> str | None:
    return shutil.which("espeak-ng") or shutil.which("espeak")


def piper_model(voice: VoiceProfile, settings: Settings) -> Path | None:
    """The voice's own model, else any installed model; needs the .json beside it."""
    folder = settings.voices_dir()
    if voice.piper_model:
        candidates = [folder / voice.piper_model]
    else:
        candidates = sorted(folder.glob("*.onnx"))
    for path in candidates:
        if path.is_file() and Path(f"{path}.json").is_file():
            return path
    return None


def select_engine(settings: Settings) -> str:
    """Resolve 'auto' to the best installed engine."""
    has_piper = bool(piper_command()) and any(settings.voices_dir().glob("*.onnx"))
    choice = settings.tts_engine
    if choice == "auto":
        return "piper" if has_piper else "espeak" if espeak_command() else "silent"
    if choice == "piper" and not has_piper:
        raise DependencyError(
            f"Piper or its voice model is missing. Install 'piper-tts' and put the .onnx and "
            f".onnx.json files in {settings.voices_dir()}."
        )
    if choice == "espeak" and not espeak_command():
        raise DependencyError("eSpeak NG is not installed (Ubuntu: sudo apt install espeak-ng).")
    if choice not in ("piper", "espeak", "silent"):
        raise DependencyError(f"Unknown speech engine '{choice}'.")
    return choice


def synthesize(
    text: str, voice: VoiceProfile, output: Path, settings: Settings, engine: str
) -> None:
    """Write `text` as a WAV file."""
    output.parent.mkdir(parents=True, exist_ok=True)
    if engine == "silent":
        save(output, np.zeros(round(estimate_duration(text) * SAMPLE_RATE), dtype=np.float32))
        return
    if engine == "piper":
        model = piper_model(voice, settings)
        command = piper_command()
        if not model or not command:
            raise DependencyError(f"Piper voice model missing in {settings.voices_dir()}.")
        args = [*command, "--model", str(model), "--output_file", str(output),
                "--length_scale", f"{voice.piper_speed:.2f}"]
    else:
        args = [str(espeak_command()), "-v", voice.espeak_voice, "-p", str(voice.pitch),
                "-s", str(voice.speed), "-w", str(output), "--stdin"]
    try:
        result = subprocess.run(args, input=text, text=True, encoding="utf-8", capture_output=True,
                                timeout=180, env=external_env())
    except (OSError, subprocess.TimeoutExpired) as error:
        raise AudioError(f"{engine} could not run: {error}") from error
    if result.returncode != 0 or not output.is_file() or output.stat().st_size < 100:
        logger.error(result.stderr)
        raise AudioError(f"{engine} failed to speak a line: {result.stderr.strip()[-300:]}")
