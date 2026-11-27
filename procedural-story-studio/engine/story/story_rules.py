"""Story patterns as data. Add a pattern here to teach the engine a new plot.

A beat is: title, location, shot, mood, cast, actions, lines, sound effects, time.
Actions are (role, action, start, end, emotion). Lines are (role, text).
Text may use {hero}, {friend}, {rival}, {mentor}.
"""

from typing import NamedTuple


class Beat(NamedTuple):
    title: str
    location: str
    shot: str
    mood: str
    cast: tuple[str, ...]
    actions: tuple[tuple[str, str, float, float, str], ...]
    lines: tuple[tuple[str, str], ...]
    effects: tuple[str, ...] = ()
    time: str = "day"


H, F, R, M, N = "hero", "friend", "rival", "mentor", "narrator"

PATTERNS: dict[str, tuple[str, tuple[Beat, ...]]] = {
    "underdog": ("{hero} Rises", (
        Beat("Humble start", "school", "wide", "calm", (H,),
             ((H, "walking", 0.0, 0.6, "sad"), (H, "idle", 0.6, 1.0, "sad")),
             ((N, "{hero} had very little money, but a very big dream."),), ("bell",)),
        Beat("The teasing", "school", "medium", "tense", (H, R),
             ((R, "pointing", 0.0, 0.5, "happy"), (R, "laughing", 0.5, 1.0, "happy"),
              (H, "idle", 0.0, 0.5, "sad"), (H, "crying", 0.5, 1.0, "sad")),
             ((R, "Nice shoes, {hero}. Did they come with a map of the holes?"),
              (H, "They have great air conditioning.")), ("laugh",)),
        Beat("A promise", "bedroom", "zoom", "sad", (H,),
             ((H, "sitting", 0.0, 0.6, "sad"), (H, "standing", 0.6, 1.0, "determined")),
             ((H, "One day I will show them. Starting tomorrow."),
              (N, "And for once, tomorrow actually meant tomorrow.")), (), "night"),
        Beat("Hard work", "shop", "tracking", "happy", (H, M),
             ((H, "running", 0.0, 0.7, "determined"), (H, "idle", 0.7, 1.0, "happy"),
              (M, "waving", 0.2, 0.6, "happy"), (M, "talking", 0.6, 1.0, "happy")),
             ((N, "{hero} worked early, studied late, and learned every day."),
              (M, "Keep going. You are getting really good at this.")), ("steps",)),
        Beat("Success", "office", "pan", "triumphant", (H, M),
             ((H, "celebrating", 0.0, 1.0, "happy"), (M, "talking", 0.0, 0.5, "surprised"),
              (M, "celebrating", 0.5, 1.0, "happy")),
             ((M, "Your little idea just became a very big company!"),
              (H, "I should probably buy a second pair of shoes.")), ("coin", "cheer")),
        Beat("The surprise", "school", "wide", "triumphant", (H, R, F),
             ((H, "walking", 0.0, 0.4, "happy"), (H, "waving", 0.4, 0.7, "happy"),
              (H, "dancing", 0.7, 1.0, "happy"), (R, "idle", 0.0, 0.3, "neutral"),
              (R, "falling", 0.3, 0.7, "surprised"), (R, "standing", 0.7, 1.0, "surprised"),
              (F, "celebrating", 0.4, 1.0, "happy")),
             ((R, "Wait. You paid for the new school library?"),
              (H, "Yes. You can borrow a book about being nice.")), ("surprise", "cheer")),
    )),
    "friendship": ("{hero} Finds a Friend", (
        Beat("All alone", "park", "wide", "sad", (H,),
             ((H, "walking", 0.0, 0.5, "sad"), (H, "sitting", 0.5, 1.0, "sad")),
             ((N, "{hero} usually spent the afternoons alone."),)),
        Beat("Hello", "park", "medium", "calm", (H, F),
             ((F, "walking", 0.0, 0.3, "happy"), (F, "waving", 0.3, 0.7, "happy"),
              (H, "idle", 0.0, 0.7, "surprised"), (H, "waving", 0.7, 1.0, "happy")),
             ((F, "Hi! I am {friend}. Want to play?"), (H, "With me? Really?")), ("pop",)),
        Beat("Together", "playground", "tracking", "happy", (H, F),
             ((H, "running", 0.0, 0.6, "happy"), (F, "running", 0.0, 0.6, "happy"),
              (H, "laughing", 0.6, 1.0, "happy"), (F, "jumping", 0.6, 1.0, "happy")),
             ((N, "One game became ten, and ten became every single day."),), ("steps", "laugh")),
        Beat("Best friends", "park", "zoom", "triumphant", (H, F),
             ((H, "dancing", 0.0, 1.0, "happy"), (F, "dancing", 0.0, 1.0, "happy")),
             ((H, "Same time tomorrow?"), (F, "I will bring the snacks.")), ("cheer",), "evening"),
    )),
    "competition": ("{hero} and the Big Contest", (
        Beat("The announcement", "school", "wide", "calm", (H, M),
             ((M, "talking", 0.0, 1.0, "happy"), (H, "idle", 0.0, 0.6, "surprised"),
              (H, "jumping", 0.6, 1.0, "happy")),
             ((M, "The big contest is this Friday!"), (H, "I am in!")), ("bell",)),
        Beat("The rival", "playground", "medium", "tense", (H, R),
             ((R, "pointing", 0.0, 0.6, "angry"), (R, "laughing", 0.6, 1.0, "happy"),
              (H, "idle", 0.0, 1.0, "determined")),
             ((R, "You? You will finish sometime next week."),), ("laugh",)),
        Beat("Practice", "park", "tracking", "happy", (H, F),
             ((H, "running", 0.0, 0.5, "determined"), (H, "falling", 0.5, 0.75, "surprised"),
              (H, "standing", 0.75, 1.0, "determined"), (F, "pointing", 0.0, 1.0, "happy")),
             ((F, "Again! You are faster every time."),), ("steps", "pop"), "evening"),
        Beat("The big day", "outdoor", "pan", "tense", (H, R),
             ((H, "running", 0.0, 1.0, "determined"), (R, "running", 0.0, 0.7, "angry"),
              (R, "falling", 0.7, 1.0, "surprised")),
             ((N, "The whole school held its breath."),), ("steps", "surprise")),
        Beat("The result", "outdoor", "zoom", "triumphant", (H, F, R),
             ((H, "celebrating", 0.0, 1.0, "happy"), (F, "jumping", 0.0, 1.0, "happy"),
              (R, "idle", 0.0, 0.6, "sad"), (R, "waving", 0.6, 1.0, "happy")),
             ((R, "Fine. That was amazing. Teach me?"), (H, "Practice starts at seven.")),
             ("cheer",)),
    )),
    "mystery": ("{hero} Solves the Mystery", (
        Beat("Something is missing", "house", "medium", "tense", (H,),
             ((H, "walking", 0.0, 0.5, "surprised"), (H, "pointing", 0.5, 1.0, "surprised")),
             ((H, "It was right here. Where did it go?"),), ("surprise",)),
        Beat("The search", "street", "tracking", "calm", (H, F),
             ((H, "walking", 0.0, 1.0, "determined"), (F, "walking", 0.0, 1.0, "neutral")),
             ((F, "Let us follow the clues."), (N, "The first clue was suspiciously sticky.")),
             ("steps",)),
        Beat("A clue", "shop", "closeup", "tense", (H, M),
             ((M, "talking", 0.0, 0.6, "neutral"), (M, "pointing", 0.6, 1.0, "neutral"),
              (H, "idle", 0.0, 1.0, "surprised")),
             ((M, "I saw something heading for the park."),), ("pop",)),
        Beat("Found it", "park", "wide", "triumphant", (H, F),
             ((H, "running", 0.0, 0.4, "happy"), (H, "celebrating", 0.4, 1.0, "happy"),
              (F, "laughing", 0.4, 1.0, "happy")),
             ((H, "We found it!"), (F, "It was in your backpack the whole time.")),
             ("cheer", "laugh"), "evening"),
    )),
    "adventure": ("The Adventure of {hero}", (
        Beat("An ordinary day", "house", "medium", "calm", (H,),
             ((H, "idle", 0.0, 0.5, "neutral"), (H, "pointing", 0.5, 1.0, "surprised")),
             ((N, "{hero} expected a perfectly ordinary day."),)),
        Beat("Setting out", "street", "tracking", "happy", (H, F),
             ((H, "walking", 0.0, 1.0, "happy"), (F, "walking", 0.0, 1.0, "happy")),
             ((F, "Where are we going?"), (H, "Somewhere we have never been.")), ("steps",)),
        Beat("The challenge", "outdoor", "wide", "tense", (H, F),
             ((H, "running", 0.0, 0.5, "determined"), (H, "jumping", 0.5, 1.0, "determined"),
              (F, "pointing", 0.0, 1.0, "surprised")),
             ((F, "That gap is huge!"), (H, "Then I will make a huge jump.")), ("whoosh",),
             "evening"),
        Beat("Made it", "park", "zoom", "triumphant", (H, F),
             ((H, "celebrating", 0.0, 1.0, "happy"), (F, "dancing", 0.0, 1.0, "happy")),
             ((N, "And that was how an ordinary day lost its title."),), ("cheer",)),
    )),
}
