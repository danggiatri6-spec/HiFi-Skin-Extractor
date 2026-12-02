"""Conservative, review-required asset classification."""
from pathlib import Path

RULES = {
    "head_skin": ("head", "face", "facial", "skin_head"),
    "body_skin": ("body", "torso", "skin_body", "skin"),
    "eyes": ("eye", "iris", "sclera", "cornea"),
    "hair": ("hair", "brow", "eyelash"),
    "clothing": ("cloth", "shirt", "pants", "dress", "jacket", "shoe"),
}


def classify_name(value: str) -> dict:
    text = value.lower().replace("-", "_").replace(" ", "_")
    for category, terms in RULES.items():
        if any(term in text for term in terms):
            return {"candidate": category, "confidence": "low", "requires_review": True}
    return {"candidate": "other", "confidence": "low", "requires_review": True}


def classify_path(path: Path) -> dict:
    return classify_name(path.stem)
