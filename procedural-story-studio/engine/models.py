"""Validated data passed between subsystems. Saved as story.json in each project."""

from __future__ import annotations

import uuid
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from core.constants import ACTIONS, EMOTIONS, LOCATIONS, MAX_DURATION, MIN_DURATION, SHOTS

Color = tuple[float, float, float]


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}"


def _member(value: str, allowed: tuple[str, ...], label: str) -> str:
    if value not in allowed:
        raise ValueError(f"unknown {label} '{value}'; choose from {', '.join(allowed)}")
    return value


class Appearance(BaseModel):
    skin: Color
    hair: Color
    shirt: Color
    pants: Color
    shoes: Color
    hair_style: Literal["flat", "spiky", "long", "cap", "bun"] = "flat"
    accessory: Literal["none", "glasses", "backpack", "tie", "bow"] = "none"


class BodyDimensions(BaseModel):
    height: float = Field(1.8, gt=0.8, lt=3.0)
    width: float = Field(1.0, gt=0.6, lt=1.6)


class VoiceProfile(BaseModel):
    espeak_voice: str = "en-us"
    pitch: int = Field(50, ge=0, le=99)
    speed: int = Field(160, ge=80, le=300)
    piper_model: str = ""  # file name inside the voices directory
    piper_speed: float = Field(1.0, gt=0.4, lt=2.5)


class Character(BaseModel):
    character_id: str
    name: str = Field(min_length=1, max_length=30)
    role: str
    appearance: Appearance
    body: BodyDimensions = BodyDimensions()
    voice: VoiceProfile = VoiceProfile()
    personality: str = "friendly"


class Action(BaseModel):
    animation_id: str = Field(default_factory=lambda: new_id("anim"))
    character_id: str
    action_type: str
    start: float = Field(0.0, ge=0.0, le=1.0)  # fraction of the scene
    end: float = Field(1.0, ge=0.0, le=1.0)
    emotion: str = "neutral"

    @field_validator("action_type")
    @classmethod
    def _action(cls, value: str) -> str:
        return _member(value, ACTIONS, "action")

    @field_validator("emotion")
    @classmethod
    def _emotion(cls, value: str) -> str:
        return _member(value, EMOTIONS, "emotion")

    @model_validator(mode="after")
    def _order(self) -> Action:
        if self.end <= self.start:
            raise ValueError("action end must be after its start")
        return self


class DialogueLine(BaseModel):
    speaker_id: str  # a character id, or "narrator"
    text: str = Field(min_length=1, max_length=300)


class Scene(BaseModel):
    scene_id: str
    title: str
    location: str
    duration: float = Field(gt=0, le=60)  # planned minimum; speech can extend it
    characters: list[str] = Field(min_length=1, max_length=4)
    actions: list[Action] = []
    dialogue: list[DialogueLine] = []
    shot: str = "medium"
    time_of_day: Literal["day", "evening", "night"] = "day"
    sound_effects: list[str] = []
    mood: Literal["calm", "happy", "sad", "tense", "triumphant"] = "calm"
    seed: int = 0

    @field_validator("location")
    @classmethod
    def _location(cls, value: str) -> str:
        return _member(value, LOCATIONS, "location")

    @field_validator("shot")
    @classmethod
    def _shot(cls, value: str) -> str:
        return _member(value, SHOTS, "shot")


class OutputSettings(BaseModel):
    orientation: Literal["vertical", "landscape"] = "vertical"
    subtitles: bool = True
    voice: bool = True
    sound_effects: bool = True
    music: bool = True


class Story(BaseModel):
    story_id: str
    title: str
    prompt: str
    genre: str
    pattern: str
    duration: int = Field(ge=MIN_DURATION, le=MAX_DURATION)
    characters: list[Character] = Field(min_length=1)
    scenes: list[Scene] = Field(min_length=1)
    output: OutputSettings = OutputSettings()
    random_seed: int
    warnings: list[str] = []

    @model_validator(mode="after")
    def _references(self) -> Story:
        known = {c.character_id for c in self.characters}
        for scene in self.scenes:
            used = set(scene.characters)
            used |= {a.character_id for a in scene.actions}
            used |= {d.speaker_id for d in scene.dialogue if d.speaker_id != "narrator"}
            if used - known:
                raise ValueError(f"{scene.scene_id} uses unknown characters: {used - known}")
            if used - set(scene.characters):
                raise ValueError(f"{scene.scene_id}: acting or speaking character is not present")
        return self

    def character(self, character_id: str) -> Character:
        return next(c for c in self.characters if c.character_id == character_id)


class AudioClip(BaseModel):
    audio_id: str
    speaker_id: str
    text: str
    start: float  # seconds from the start of the video
    duration: float
    file_path: str
