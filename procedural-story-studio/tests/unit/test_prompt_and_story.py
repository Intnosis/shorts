import pytest
from pydantic import ValidationError

from core.constants import LOCATIONS
from core.exceptions import PromptError
from engine.models import Story
from engine.prompt.interpreter import interpret
from engine.story.story_generator import generate_story
from engine.story.story_rules import PATTERNS
from tests.conftest import ACCEPTANCE_PROMPT


def test_acceptance_prompt_is_interpreted():
    request = interpret(ACCEPTANCE_PROMPT)
    assert (request.pattern, request.tone) == ("underdog", "funny")
    assert "school" in request.locations


def test_name_duration_format_colour_and_brand():
    request = interpret("A 30 second landscape Roblox story about a girl named Mia in a red "
                        "hoodie who finds a lost dog in the park")
    assert request.hero_name == "Mia"
    assert request.duration == 30
    assert request.orientation == "landscape"
    assert request.shirt_color is not None
    assert any("roblox" in w for w in request.warnings)


@pytest.mark.parametrize("bad", ["", "hello there", "word " * 600])
def test_invalid_prompts(bad):
    with pytest.raises(PromptError):
        interpret(bad)


def test_story_meets_acceptance_shape(story):
    assert len(story.scenes) >= 5
    assert story.title
    locations = {s.location for s in story.scenes}
    assert {"school", "shop", "office"} <= locations


def test_same_seed_is_reproducible_and_seeds_differ():
    assert generate_story(ACCEPTANCE_PROMPT, 7) == generate_story(ACCEPTANCE_PROMPT, 7)
    assert generate_story(ACCEPTANCE_PROMPT, 7) != generate_story(ACCEPTANCE_PROMPT, 8)


def test_revisited_location_keeps_its_layout(story):
    seeds = {s.seed for s in story.scenes if s.location == "school"}
    assert len(seeds) == 1


@pytest.mark.parametrize("pattern", PATTERNS)
def test_every_pattern_builds_a_valid_story(pattern):
    word = {"underdog": "poor", "friendship": "friends", "competition": "race",
            "mystery": "missing", "adventure": "journey"}[pattern]
    story = generate_story(f"A story about a {word} kid", 1)
    assert story.pattern == pattern
    assert len(story.scenes) >= 3
    assert all(s.location in LOCATIONS for s in story.scenes)


def test_json_round_trip_and_reference_validation(story):
    assert Story.model_validate_json(story.model_dump_json()) == story
    data = story.model_dump()
    data["scenes"][0]["characters"] = ["nobody"]
    with pytest.raises(ValidationError):
        Story.model_validate(data)
