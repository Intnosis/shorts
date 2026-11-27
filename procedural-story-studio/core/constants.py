"""Project-wide constants."""

APP_NAME = "ProceduralStoryStudio"
APP_TITLE = "Procedural Story Studio"
VERSION = "0.1.0"

SAMPLE_RATE = 44100
MIN_DURATION = 15
MAX_DURATION = 60
DEFAULT_DURATION = 45

LOCATIONS = (
    "school", "house", "street", "office", "park",
    "shop", "restaurant", "playground", "bedroom", "outdoor",
)
INDOOR_LOCATIONS = frozenset({"school", "house", "office", "shop", "restaurant", "bedroom"})
ACTIONS = (
    "idle", "walking", "running", "jumping", "sitting", "standing", "talking",
    "laughing", "crying", "waving", "pointing", "dancing", "falling", "celebrating",
)
EMOTIONS = ("neutral", "happy", "sad", "angry", "surprised", "determined")
SHOTS = ("wide", "medium", "closeup", "tracking", "pan", "zoom")
