"""Create the original cast: names, colours, proportions and voices."""

from __future__ import annotations

import random

from engine.models import Appearance, BodyDimensions, Character, VoiceProfile

NAMES = ("Milo", "Nia", "Tobi", "Juno", "Pip", "Rhea", "Kai", "Bea", "Oren", "Lumi", "Dax", "Suri")
SKINS = ((0.80, 0.52, 0.32), (0.55, 0.30, 0.16), (0.90, 0.66, 0.46), (0.32, 0.16, 0.08))
HAIRS = ((0.03, 0.02, 0.015), (0.18, 0.07, 0.02), (0.60, 0.36, 0.06), (0.35, 0.05, 0.02))
SHIRTS = ((0.07, 0.30, 0.65), (0.65, 0.10, 0.10), (0.10, 0.45, 0.22), (0.45, 0.14, 0.55),
          (0.85, 0.45, 0.04), (0.05, 0.45, 0.50))
PANTS = ((0.04, 0.06, 0.14), (0.13, 0.09, 0.05), (0.08, 0.08, 0.09), (0.05, 0.16, 0.28))
NARRATOR_VOICE = VoiceProfile(espeak_voice="en-us", pitch=42, speed=165)

# role: (height, hair style, accessory, personality, voice)
ROLES = {
    "hero": (1.65, "spiky", "backpack", "hopeful", VoiceProfile(pitch=62, speed=165)),
    "friend": (1.60, "long", "bow", "cheerful",
               VoiceProfile(espeak_voice="en-us+f3", pitch=68, speed=170)),
    "rival": (1.85, "cap", "none", "boastful",
              VoiceProfile(espeak_voice="en-gb+m3", pitch=34, speed=160)),
    "mentor": (1.95, "bun", "glasses", "patient",
               VoiceProfile(espeak_voice="en-gb+f4", pitch=46, speed=150)),
}


def generate_cast(
    rng: random.Random,
    hero_name: str | None = None,
    hero_shirt: tuple[float, float, float] | None = None,
) -> dict[str, Character]:
    names = rng.sample([n for n in NAMES if n != hero_name], len(ROLES))
    shirts = rng.sample(SHIRTS, len(ROLES))
    cast = {}
    for index, (role, (height, hair_style, accessory, personality, voice)) in enumerate(
        ROLES.items()
    ):
        name = hero_name if role == "hero" and hero_name else names[index]
        cast[role] = Character(
            character_id=f"char_{role}",
            name=name,
            role=role,
            appearance=Appearance(
                skin=rng.choice(SKINS),
                hair=rng.choice(HAIRS),
                shirt=hero_shirt if role == "hero" and hero_shirt else shirts[index],
                pants=rng.choice(PANTS),
                shoes=(0.025, 0.02, 0.018),
                hair_style=hair_style,
                accessory=accessory,
            ),
            body=BodyDimensions(height=height, width=round(rng.uniform(0.92, 1.1), 2)),
            voice=voice.model_copy(),
            personality=personality,
        )
    return cast
