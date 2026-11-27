"""Settings, stored outside the source tree. No machine-specific paths in code."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

from platformdirs import user_data_dir
from pydantic import BaseModel, ValidationError

from core.constants import APP_NAME

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def data_home() -> Path:
    """Directory for projects, settings and logs (override with PSS_HOME)."""
    path = Path(os.environ.get("PSS_HOME") or user_data_dir(APP_NAME, appauthor=False))
    path.mkdir(parents=True, exist_ok=True)
    return path


class Settings(BaseModel):
    """User settings. Empty strings mean "find automatically"."""

    blender_path: str = ""
    ffmpeg_path: str = ""
    ffprobe_path: str = ""
    tts_engine: str = "auto"  # auto | piper | espeak | silent
    piper_voices_dir: str = ""
    render_engine: str = "eevee"  # eevee | cycles | workbench
    min_free_gb: float = 1.0

    @classmethod
    def load(cls) -> Settings:
        path = data_home() / "settings.json"
        values: dict = {}
        if path.exists():
            try:
                values = json.loads(path.read_text(encoding="utf-8"))
                cls.model_validate(values)
            except (json.JSONDecodeError, ValidationError, OSError):
                values = {}
        for name in cls.model_fields:
            env = os.environ.get(f"PSS_{name.upper()}")
            if env:
                values[name] = env
        return cls.model_validate(values)

    def save(self) -> None:
        path = data_home() / "settings.json"
        path.write_text(self.model_dump_json(indent=2), encoding="utf-8")

    def voices_dir(self) -> Path:
        return Path(self.piper_voices_dir) if self.piper_voices_dir else data_home() / "voices"

    def find_tool(self, name: str) -> str | None:
        """Locate 'blender', 'ffmpeg' or 'ffprobe'; return None when missing."""
        configured = getattr(self, f"{name}_path", "")
        if configured:
            return configured if Path(configured).is_file() else None
        return shutil.which(name)
