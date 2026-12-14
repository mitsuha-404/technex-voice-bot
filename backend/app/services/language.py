import re
from typing import Literal

LanguageCode = Literal["en", "hi"]

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")

FALLBACK_ANSWERS: dict[LanguageCode, str] = {
    "en": (
        "I'm sorry, that seems outside the scope of Technex 2026. "
        "I am the voice assistant for Technex 2026 at St. Vincent Pallotti College of Engineering and Technology, Nagpur, happening on 19 and 20 December. "
        "You can ask me about the 13 events, venues, total rounds, registration fees, prize pools, or our mentors, faculty, and coordinators."
    ),
    "hi": (
        "माफ़ कीजिए, यह सवाल टेकनेक्स 2026 के विषय से बाहर है। "
        "मैं सेंट विंसेंट पलोटी कॉलेज ऑफ इंजीनियरिंग एंड टेक्नोलॉजी, नागपुर के टेकनेक्स 2026 का वॉइस असिस्टेंट हूँ, जो 19 और 20 दिसंबर को आयोजित हो रहा है। "
        "आप मुझसे सभी 13 इवेंट्स, वेन्यू, कुल राउंड्स, रजिस्ट्रेशन फीस, प्राइज पूल, या हमारे मेंटर्स, फैकल्टी और कोऑर्डिनेटर्स के बारे में पूछ सकते हैं।"
    ),
}

UNKNOWN_IN_SCOPE_ANSWERS: dict[LanguageCode, str] = {
    "en": (
        "I don't currently have verified information for that TECHNEX or SVPCET question. "
        "Please ask the event help desk or the relevant coordinator for the most accurate answer."
    ),
    "hi": (
        "मेरे पास इस टेकनेक्स या एसवीपीसीईटी सवाल की अभी सत्यापित जानकारी उपलब्ध नहीं है। "
        "कृपया सटीक जानकारी के लिए इवेंट हेल्प डेस्क या संबंधित कोऑर्डिनेटर से पूछें।"
    ),
}


def detect_language(text: str, requested_language: str | None = None) -> LanguageCode:
    """Detect Hindi if Devanagari script is present; otherwise honor requested language."""
    if _DEVANAGARI_RE.search(text):
        return "hi"
    if requested_language == "hi":
        return "hi"
    return "en"
