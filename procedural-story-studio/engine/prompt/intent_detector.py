"""Choose a story pattern and tone from synonym lists (rule based, English only)."""

PATTERN_WORDS = {
    "underdog": ("poor", "bullied", "bully", "bullies", "teased", "rich", "successful",
                 "success", "millionaire", "work", "works", "working", "hard", "dream"),
    "friendship": ("friend", "friends", "friendship", "lonely", "shy", "together", "share"),
    "competition": ("race", "contest", "competition", "win", "wins", "match", "game",
                    "talent", "dance", "champion", "tournament"),
    "mystery": ("lost", "missing", "find", "finds", "search", "mystery", "treasure",
                "secret", "disappeared", "stolen"),
    "adventure": ("adventure", "journey", "explore", "explores", "travel", "quest", "brave"),
}
TONE_WORDS = {
    "funny": ("funny", "comedy", "hilarious", "silly", "joke"),
    "sad": ("sad", "emotional", "touching", "heartbreaking"),
    "inspiring": ("inspiring", "motivational", "inspirational", "never"),
    "exciting": ("exciting", "action", "thrilling", "epic"),
}


def score(tokens: list[str], table: dict[str, tuple[str, ...]]) -> dict[str, int]:
    return {name: sum(t in words for t in tokens) for name, words in table.items()}


def detect_pattern(tokens: list[str]) -> tuple[str, int]:
    """Return (pattern, number of matching words); 'adventure' when nothing matches."""
    scores = score(tokens, PATTERN_WORDS)
    best = max(scores, key=lambda name: scores[name])
    return (best, scores[best]) if scores[best] else ("adventure", 0)


def detect_tone(tokens: list[str]) -> str:
    scores = score(tokens, TONE_WORDS)
    best = max(scores, key=lambda name: scores[name])
    return best if scores[best] else "inspiring"
