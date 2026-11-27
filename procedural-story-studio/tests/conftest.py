import pytest

from core.config import Settings
from engine.story.story_generator import generate_story

ACCEPTANCE_PROMPT = (
    "Create a funny story about a poor blocky character who gets bullied at school, starts "
    "working hard, becomes rich, and surprises everyone.")


@pytest.fixture(autouse=True)
def isolated_home(tmp_path, monkeypatch):
    monkeypatch.setenv("PSS_HOME", str(tmp_path / "home"))


@pytest.fixture
def story():
    return generate_story(ACCEPTANCE_PROMPT)


@pytest.fixture
def settings():
    return Settings(tts_engine="silent", min_free_gb=0.1)
