import re

# Keep ASCII letters/digits, whitespace, and Devanagari characters (\u0900-\u097F)
_PUNCTUATION_RE = re.compile(r"[^\w\s\u0900-\u097F]", re.UNICODE)
_MULTISPACE_RE = re.compile(r"\s+")

_FILLER_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "am", "be",
    "what", "which", "who", "where", "when", "why", "how",
    "tell", "me", "about", "please", "kindly", "can", "you", "could",
    "do", "does", "did", "i", "want", "to", "know", "of", "in", "for", "on", "at", "there", "all",
    "kya", "hai", "hain", "ho", "hoga", "hogi", "ka", "ki", "ke", "ko", "se", "me", "mein", "pe", "par",
    "bata", "batao", "bataye", "bataiye", "batayiye", "bolo", "kripya", "kaise", "kitna", "kitni", "kitne",
    "kaun", "kon", "kaunse", "kahan", "kaha", "kab", "bare", "baare", "kuch", "aur",
    "क्या", "है", "हैं", "हो", "होगा", "होगी", "का", "की", "के", "को", "से", "में", "पर",
    "बताओ", "बताइए", "बोलो", "कृपया", "कैसे", "कितना", "कितनी", "कितने",
    "कौन", "कहाँ", "कहां", "कब", "बारे", "कुछ", "और",
}

_OUT_OF_CONTEXT_TERMS = {
    "weather", "temperature", "rain", "forecast", "climate",
    "joke", "jokes", "funny", "meme",
    "song", "songs", "music", "singer", "lyrics",
    "movie", "movies", "film", "actor", "actress", "netflix",
    "news", "headlines", "politics", "election", "minister", "prime minister", "president",
    "capital of", "population of", "story", "poem", "shayari",
    "cricket score", "ipl", "world cup", "football", "fifa",
    "stock", "stocks", "share market", "bitcoin", "crypto", "gold price",
    "recipe", "cook", "cooking", "restaurant", "pizza", "biryani",
    "horoscope", "zodiac", "astrology",
    "traffic", "flight", "train", "railway", "metro",
    "mausam", "chutkula", "gaana", "gana", "samachar", "khabar",
    "मौसम", "चुटकुला", "गाना", "फिल्म", "समाचार", "खबर", "ताज़ा",
}

_DOMAIN_ANCHORS = {
    "technex", "svpcet", "pallotti", "vincent", "hackathon", "hardware",
    "envision", "vortex", "valorant", "gamer", "gamers", "conquest", "bgmi",
    "cricket 24", "rc24", "apex", "ctf", "bizcon", "coastal", "clash",
    "robo sumo", "robosumo", "overdrive", "techquest", "agentic", "designx",
    "टेकनेक्स", "पलोटी", "हैकथॉन",
}

_SUPPORTED_COLLEGE_TERMS = {
    "admission", "admissions", "hostel", "placement", "placements",
    "college", "course", "courses", "library", "transport",
    "एडमिशन", "दाखिला", "हॉस्टल", "प्लेसमेंट", "कॉलेज",
}

_MIXED_SPLIT_RE = re.compile(
    r"\b(?:and\s+also|also|and|plus)\b|(?:\bऔर\b)|(?:,)",
    re.IGNORECASE,
)


def strip_supported_mixed_clause(text: str) -> str:
    """Drop clearly out-of-context clauses from mixed queries while preserving all relevant clauses."""
    norm = normalize_text(text)
    if not norm:
        return norm

    parts = [part.strip() for part in _MIXED_SPLIT_RE.split(text) if part.strip()]
    if len(parts) <= 1:
        return norm

    kept = [
        normalize_text(part)
        for part in parts
        if normalize_text(part) and not is_clearly_out_of_context(part)
    ]
    if kept and any(any(anchor in clause for anchor in _DOMAIN_ANCHORS) for clause in kept):
        return " ".join(kept)
    return norm


def is_clearly_out_of_context(text: str) -> bool:
    """Return True if the query clearly asks about an off-topic subject unrelated to Technex/SVPCET."""
    norm = normalize_text(text)
    if not norm:
        return False
    if any(anchor in norm for anchor in _DOMAIN_ANCHORS):
        return False
    tokens = set(norm.split())
    for term in _OUT_OF_CONTEXT_TERMS:
        if " " in term:
            if term in norm:
                return True
        elif term in tokens:
            return True
    return False


def normalize_text(text: str) -> str:
    """Lowercase, strip punctuation, and collapse extra whitespace."""
    cleaned = _PUNCTUATION_RE.sub(" ", text.lower().strip())
    return _MULTISPACE_RE.sub(" ", cleaned).strip()


def extract_core_text(text: str) -> str:
    """Remove common filler/question words so matching focuses on the topic."""
    normalized = normalize_text(text)
    tokens = [tok for tok in normalized.split() if tok not in _FILLER_WORDS]
    return " ".join(tokens) if tokens else normalized
