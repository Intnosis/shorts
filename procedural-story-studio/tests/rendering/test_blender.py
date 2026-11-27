"""Real Blender renders (slow). Skipped when Blender is not available."""

import os

import pytest
from PIL import Image, ImageStat

from core.config import Settings
from engine.rendering.export_manager import preview_still

available = bool(os.environ.get("PSS_BPY_PYTHON") or Settings.load().find_tool("blender"))


@pytest.mark.skipif(not available, reason="Blender not installed")
@pytest.mark.parametrize("scene_index", [0, 2, 3, 4])
def test_scene_still_renders(story, tmp_path, scene_index):
    settings = Settings.load()
    settings.render_engine = os.environ.get("PSS_RENDER_ENGINE", "cycles")
    image = preview_still(story, scene_index, tmp_path, settings)
    with Image.open(image) as frame:
        assert frame.size == (360, 640)
        assert max(ImageStat.Stat(frame).stddev) > 10  # not a blank frame
