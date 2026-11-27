"""Turn a prompt into a structured request. This is keyword matching, not understanding."""

from __future__ import annotations

from pydantic import BaseModel

from core.constants import DEFAULT_DURATION, MAX_DURATION, MIN_DURATION
from core.exceptions import PromptError
from engine.prompt import entity_extractor as entities
from engine.prompt import intent_detector as intents
from engine.prompt.tokenizer import normalize, tokenize

BLOCKED_BRANDS = ("roblox", "minecraft", "lego", "disney", "pokemon", "mario", "marvel", "sonic")


class PromptRequest(BaseModel):
    prompt: str
    pattern: str
    tone: str
    hero_name: str | None = None
    locations: list[str] = []
    duration: int = DEFAULT_DURATION
    orientation: str = "vertical"
    shirt_color: tuple[float, float, float] | None = None
    warnings: list[str] = []


def interpret(prompt: str) -> PromptRequest:
    text = normalize(prompt)
    tokens = tokenize(text)
    if len(tokens) < 3:
        raise PromptError("Describe the story in at least three words.")
    if len(text) > 2000:
        raise PromptError("The prompt is too long (maximum 2000 characters).")

    warnings: list[str] = []
    pattern, matches = intents.detect_pattern(tokens)
    if not matches:
        warnings.append("No known story theme was recognised; using the general adventure pattern.")
    duration = entities.extract_duration(text) or DEFAULT_DURATION
    if not MIN_DURATION <= duration <= MAX_DURATION:
        warnings.append(f"Duration limited to {MIN_DURATION}-{MAX_DURATION} seconds.")
        duration = min(MAX_DURATION, max(MIN_DURATION, duration))
    if brands := sorted(set(tokens) & set(BLOCKED_BRANDS)):
        warnings.append(f"Brand names ignored ({', '.join(brands)}); original designs are used.")

    return PromptRequest(
        prompt=text,
        pattern=pattern,
        tone=intents.detect_tone(tokens),
        hero_name=entities.extract_name(text),
        locations=entities.extract_locations(tokens),
        duration=duration,
        orientation=entities.extract_orientation(tokens) or "vertical",
        shirt_color=entities.extract_shirt_color(text),
        warnings=warnings,
    )
