"""Dependency checks shared by the CLI, the setup script and the settings screen."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from dataclasses import dataclass

import psutil

from core.config import Settings, data_home
from core.task_manager import external_env
from engine.audio.tts_engine import espeak_command, piper_command


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    required: bool
    detail: str


def _version(command: list[str]) -> str:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=60,
                                env=external_env())
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"cannot run: {error}"
    lines = (result.stdout or result.stderr).strip().splitlines()
    return lines[0] if lines else "found"


def run_checks(settings: Settings) -> list[Check]:
    version = sys.version_info
    checks = [Check("Python 3.11+", version >= (3, 11), True, sys.version.split()[0])]
    for module in ("numpy", "pydantic", "PIL", "soundfile", "loguru", "platformdirs", "psutil"):
        found = importlib.util.find_spec(module) is not None
        checks.append(Check(f"Python package {module}", found, True,
                            "installed" if found else "run: pip install -r requirements.txt"))
    gui = importlib.util.find_spec("PySide6") is not None
    checks.append(Check("PySide6 (desktop app)", gui, False,
                        "installed" if gui else "pip install PySide6"))
    for name, flag in (("blender", "--version"), ("ffmpeg", "-version"), ("ffprobe", "-version")):
        path = settings.find_tool(name)
        checks.append(Check(name, bool(path), True,
                            _version([path, flag]) if path else "not found"))
    piper = bool(piper_command())
    voices = len(list(settings.voices_dir().glob("*.onnx")))
    checks.append(Check("Piper voices", piper and voices > 0, False,
                        f"piper {'installed' if piper else 'missing'}, {voices} voice model(s) "
                        f"in {settings.voices_dir()}"))
    checks.append(Check("eSpeak NG", bool(espeak_command()), False,
                        espeak_command() or "not found (fallback voice)"))
    smi = shutil.which("nvidia-smi")
    gpu = _version([smi, "--query-gpu=name,memory.total,driver_version",
                    "--format=csv,noheader"]) if smi else "no NVIDIA GPU detected"
    checks.append(Check("NVIDIA GPU", bool(smi) and "cannot" not in gpu, False, gpu))
    memory = psutil.virtual_memory().total / 1e9
    checks.append(Check("Memory", memory >= 7, False, f"{memory:.1f} GB total"))
    free = shutil.disk_usage(data_home()).free / 1e9
    checks.append(Check("Free disk space", free >= 5, False, f"{free:.1f} GB free"))
    return checks


def format_report(checks: list[Check]) -> str:
    lines = []
    for check in checks:
        mark = "OK  " if check.ok else ("FAIL" if check.required else "WARN")
        lines.append(f"[{mark}] {check.name}: {check.detail}")
    return "\n".join(lines)


def all_required_ok(checks: list[Check]) -> bool:
    return all(c.ok for c in checks if c.required)
