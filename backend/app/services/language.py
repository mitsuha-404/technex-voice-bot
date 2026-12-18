import re

FALLBACK_ANSWER = (
    "I'm sorry, that seems outside the scope of Technex 2026. "
    "I am the voice assistant for Technex 2026 at St. Vincent Pallotti College of Engineering and Technology, Nagpur, happening on 19 and 20 December. "
    "You can ask me about the 13 events, venues, total rounds, registration fees, prize pools, or our mentors, faculty, and coordinators."
)

UNKNOWN_IN_SCOPE_ANSWER = (
    "I don't currently have verified information for that TECHNEX or SVPCET question. "
    "Please ask the event help desk or the relevant coordinator for the most accurate answer."
)

_PHONE_NUMBER_RE = re.compile(
    r"\s+(?:(?:at|phone|number|mobile|contact)\s+)?"
    r"(?<!\d)(?:\d{5}\s+\d{5}|\d{10})(?!\d)",
    re.IGNORECASE,
)
_SPACE_BEFORE_PUNCTUATION_RE = re.compile(r"\s+([,.;])")
_REPEATED_PUNCTUATION_RE = re.compile(r"([,.;])(?:\s*[,.;])+")
_WHITESPACE_RE = re.compile(r"\s+")


def sanitize_spoken_answer(answer: str) -> str:
    """Remove phone-number contact details from speech while retaining display data."""
    sanitized = _PHONE_NUMBER_RE.sub("", answer)
    sanitized = _SPACE_BEFORE_PUNCTUATION_RE.sub(r"\1", sanitized)
    sanitized = _REPEATED_PUNCTUATION_RE.sub(r"\1", sanitized)
    sanitized = _WHITESPACE_RE.sub(" ", sanitized)
    return sanitized.strip(" ,")
