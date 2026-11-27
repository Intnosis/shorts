"""Build a validated, reproducible Story from a prompt and a seed."""

from __future__ import annotations

import hashlib
import random

from engine.characters.character_generator import generate_cast
from engine.models import Action, DialogueLine, OutputSettings, Scene, Story
from engine.prompt.interpreter import PromptRequest, interpret
from engine.story.story_rules import PATTERNS, Beat


def seed_from_prompt(prompt: str) -> int:
    return int.from_bytes(hashlib.sha256(prompt.encode()).digest()[:4], "big")


def _choose_location(beat: Beat, index: int, request: PromptRequest, replaced: dict) -> str:
    """The first location named in the prompt replaces the opening setting everywhere."""
    if index == 0 and request.locations and beat.location not in request.locations:
        replaced[beat.location] = request.locations[0]
    return replaced.get(beat.location, beat.location)


def _build_scene(index, beat: Beat, cast, location: str, duration: float, seed: int) -> Scene:
    ids = {role: character.character_id for role, character in cast.items()}
    names = {role: character.name for role, character in cast.items()}
    return Scene(
        scene_id=f"scene_{index + 1:02d}",
        title=beat.title,
        location=location,
        duration=duration,
        characters=[ids[role] for role in beat.cast],
        actions=[
            Action(animation_id=f"s{index + 1}_a{n}", character_id=ids[role], action_type=kind,
                   start=start, end=end, emotion=emotion)
            for n, (role, kind, start, end, emotion) in enumerate(beat.actions)
        ],
        dialogue=[
            DialogueLine(speaker_id=ids.get(role, "narrator"), text=text.format(**names))
            for role, text in beat.lines
        ],
        shot=beat.shot,
        time_of_day=beat.time,
        sound_effects=list(beat.effects),
        mood=beat.mood,
        seed=seed,
    )


def generate_story(prompt: str, seed: int | None = None) -> Story:
    """The same prompt and seed always produce the same story."""
    request = interpret(prompt)
    seed = seed_from_prompt(request.prompt) if seed is None else seed
    rng = random.Random(seed)
    title, beats = PATTERNS[request.pattern]
    cast = generate_cast(rng, request.hero_name, request.shirt_color)

    duration = round(request.duration / len(beats), 2)
    replaced: dict[str, str] = {}
    place_seeds: dict[str, int] = {}
    scenes = []
    for index, beat in enumerate(beats):
        location = _choose_location(beat, index, request, replaced)
        # One seed per location keeps a revisited set identical.
        place_seed = place_seeds.setdefault(location, rng.randrange(2**31))
        scenes.append(_build_scene(index, beat, cast, location, duration, place_seed))

    used = {cid for scene in scenes for cid in scene.characters}
    return Story(
        story_id=f"story_{seed:08x}",
        title=title.format(hero=cast["hero"].name),
        prompt=request.prompt,
        genre=request.tone,
        pattern=request.pattern,
        duration=request.duration,
        characters=[c for c in cast.values() if c.character_id in used],
        scenes=scenes,
        output=OutputSettings(orientation=request.orientation),
        random_seed=seed,
        warnings=request.warnings,
    )
