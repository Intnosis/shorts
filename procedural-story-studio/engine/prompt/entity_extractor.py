"""Pull names, locations, duration, format and colours out of a prompt."""

import re

LOCATION_WORDS = {
    "school": ("school", "classroom", "class"),
    "house": ("house", "home"),
    "street": ("street", "city", "town", "road"),
    "office": ("office", "company", "business"),
    "park": ("park", "garden", "forest"),
    "shop": ("shop", "store", "market"),
    "restaurant": ("restaurant", "cafe", "diner"),
    "playground": ("playground",),
    "bedroom": ("bedroom",),
    "outdoor": ("outside", "outdoors", "mountain", "countryside", "field"),
}
COLORS = {
    "red": (0.75, 0.08, 0.06), "blue": (0.07, 0.22, 0.72), "green": (0.08, 0.50, 0.14),
    "yellow": (0.90, 0.68, 0.05), "purple": (0.34, 0.09, 0.55), "orange": (0.88, 0.30, 0.03),
    "pink": (0.88, 0.25, 0.46), "black": (0.02, 0.02, 0.025), "white": (0.85, 0.85, 0.85),
}
_NOT_NAMES = {"A", "An", "The", "His", "Her", "Their", "He", "She", "They", "It", "And", "Who"}


def extract_name(text: str) -> str | None:
    """Only explicit forms ('named Mia', 'called Max') are recognised."""
    match = re.search(r"\b(?i:named|called|name is)\s+([A-Z][a-zA-Z]{1,19})", text)
    if match and match.group(1) not in _NOT_NAMES:
        return match.group(1)
    return None


def extract_locations(tokens: list[str]) -> list[str]:
    found: list[str] = []
    for token in tokens:
        for location, words in LOCATION_WORDS.items():
            if token in words and location not in found:
                found.append(location)
    return found


def extract_duration(text: str) -> int | None:
    match = re.search(r"(\d{1,3})\s*-?\s*(?:seconds?|secs?|s\b)", text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    if re.search(r"\b(?:one|1|a)[ -]minute\b", text, re.IGNORECASE):
        return 60
    return None


def extract_orientation(tokens: list[str]) -> str | None:
    if {"landscape", "horizontal", "widescreen"} & set(tokens):
        return "landscape"
    if {"vertical", "portrait", "shorts", "tiktok", "reels"} & set(tokens):
        return "vertical"
    return None


def extract_shirt_color(text: str) -> tuple[float, float, float] | None:
    names = "|".join(COLORS)
    pattern = rf"\b({names})\s+(?:shirt|hoodie|jacket|t-shirt|sweater|dress)"
    match = re.search(pattern, text, re.IGNORECASE)
    return COLORS[match.group(1).lower()] if match else None
