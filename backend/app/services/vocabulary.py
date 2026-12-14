import re

# Official names and tightly scoped transcription variants.
VOCABULARY: dict[str, list[str]] = {
    "TECHNEX": [
        "technex", "tech nex", "tech-nex", "techneks", "techniks", "technics",
        "tech next", "tech necks", "टेकनेक्स", "टेक्नेक्स", "टेक नेक्स",
    ],
    "SVPCET": [
        "svpcet", "s v p c e t", "svp cet", "sv p c e t", "एसवीपीसीईटी",
    ],
    "Hack The Hardware": [
        "hack the hardware", "hack hardware", "hack the hard ware",
        "hack a hardware", "हैक द हार्डवेयर", "हैक हार्डवेयर",
    ],
    "Hackathon": [
        "hackathon", "hack a thon", "hack a thorn", "हैकथॉन", "हैकाथॉन", "हैक थॉन",
    ],
    "Envision": [
        "envision", "en vision", "en-vision", "invision", "in vision", "n vision",
        "n-vision", "an vision", "and vision", "emvision",
        "एनविज़न", "एनविजन", "एन विज़न", "एन विजन", "इनविज़न", "इन विज़न", "इन विजन", "वीज़न",
    ],
    "Vortex": [
        "vortex", "war tex", "vore tex", "वोर्टेक्स", "वॉर्टेक्स", "वर्टेक्स",
    ],
    "Gamers Conquest 3.0": [
        "gamers conquest 3.0", "gamers conquest 3 point 0", "gamers conquest",
        "gamer conquest", "gamer's conquest", "gamers contest",
        "गेमर्स कॉन्क्वेस्ट", "गेमर कॉन्क्वेस्ट",
    ],
    "APEX CTF": [
        "apex ctf", "apex c t f", "apex see tf", "apx ctf",
        "एपेक्स सीटीएफ", "अपेक्स सीटीएफ",
    ],
    "BIZCON 2026": [
        "bizcon 2026", "bizcon", "biz con", "biscon", "biz corn",
        "बिज़कॉन", "बिजकॉन", "बिज़ कॉन",
    ],
    "Coastal Clash 3.0": [
        "coastal clash 3.0", "coastal clash 3 point 0", "coastal clash",
        "costal clash", "coastal class", "कोस्टल क्लैश", "कोस्टल क्लास",
    ],
    "Robo Sumo": [
        "robo sumo", "robosumo", "robot sumo", "रोबो सूमो", "रोबो सुमो",
    ],
    "Overdrive": [
        "overdrive", "over drive", "ओवरड्राइव", "ओवर ड्राइव",
    ],
    "TECHQUEST 2k26": [
        "techquest 2k26", "tech quest 2k26", "techquest 2026", "tech quest 2026",
        "techquest", "tech quest", "टेकक्वेस्ट", "टेक क्वेस्ट",
    ],
    "Agentic Arena": [
        "agentic arena", "agentic ai arena", "agent arena",
        "एजेंटिक एरीना", "एजेंटिक अरीना",
    ],
    "DesignX Studio": [
        "designx studio", "design x studio", "design next studio",
        "designs studio", "designx", "design x",
        "डिज़ाइनएक्स स्टूडियो", "डिजाइन एक्स स्टूडियो", "डिज़ाइन एक्स",
    ],
}

PEOPLE: dict[str, list[str]] = {
    "Paul Chandrankunnel": ["paul chandrankunnel", "fr paul chandrankunnel", "पॉल चंद्रनकुनेल"],
    "Prashant B. Maheshwary": ["prashant maheshwary", "prashant b maheshwary", "प्रशांत माहेश्वरी"],
    "Shankar G. Gadhve": ["shankar gadhve", "shankar g gadhve", "shankar gadve", "शंकर गधवे"],
    "Deepali K. Borakhede": [
        "deepali borakhede", "deepali k borakhede", "deepali borakhade", "दीपाली बोराखेड़े",
    ],
    "Suyog U. Dhote": ["suyog dhote", "suyog u dhote", "सुयोग धोटे"],
    "Vaibhav Varma": ["vaibhav varma", "vaibhav verma", "वैभव वर्मा"],
    "Kartik Rao Barnala": ["kartik rao barnala", "kartik rao", "कार्तिक राव बरनाला"],
    "Gunjan Dhore": ["gunjan dhore", "गुंजन धोरे"],
    "Bhumika Verma": ["bhumika verma", "भूमिका वर्मा"],
    "Kelvin Cherian": ["kelvin cherian", "केल्विन चेरियन"],
    "Om Gawande": ["om gawande", "ओम गावंडे"],
    "Lalit Rathod": ["lalit rathod", "ललित राठौड़"],
    "Kevin Fernandes": ["kevin fernandes", "केविन फर्नांडिस"],
    "Dhanshri Wanjari": ["dhanshri wanjari", "धनश्री वंजारी"],
    "Swadhin Upadhyay": ["swadhin upadhyay", "स्वाधीन उपाध्याय"],
    "Yug Thakur": ["yug thakur", "युग ठाकुर"],
    "Vedant Ghatole": ["vedant ghatole", "वेदांत घटोले"],
    "Arpit Kharwade": ["arpit kharwade"],
    "Shravani Bobde": ["shravani bobde"],
    "Vedant Bhaganagare": ["vedant bhaganagare"],
    "Arpit Tiwari": ["arpit tiwari", "अर्पित तिवारी"],
    "Tanushri Kalaskar": ["tanushri kalaskar"],
    "Abhinav Singh": ["abhinav singh", "अभिनव सिंह"],
    "Yash Lute": ["yash lute", "यश लुटे"],
    "Alan Biju": ["alan biju"],
    "Sneha Agrawal": ["sneha agrawal"],
    "Yug Meshram": ["yug meshram"],
    "Shreyash Tiwari": ["shreyash tiwari"],
    "Rishi Walokar": ["rishi walokar"],
    "Zubiya Khushgil Khan": ["zubiya khushgil khan", "zubiya khushgil"],
    "Abel Koshy": ["abel koshy"],
    "Vishwesh Shanware": ["vishwesh shanware"],
    "Dewanshu Patle": ["dewanshu patle"],
    "Laksh Bhure": ["laksh bhure"],
    "Kartikeya Shivankar": ["kartikeya shivankar"],
    "R. Bhavya Naidu": ["bhavya naidu", "r bhavya naidu"],
    "Rishika Appa": ["rishika appa"],
    "Akash Bhanuse": ["akash bhanuse"],
    "Raj Kubde": ["raj kubde"],
    "Devansh Yadav": ["devansh yadav"],
    "Kaushik Khodke": ["kaushik khodke"],
    "Anushree Khobe": ["anushree khobe"],
    "Waniya Margo": ["waniya margo"],
    "Shivam Pote": ["shivam pote"],
}

# Context indicators that show the speaker is asking about a Technex/college event or entity
DOMAIN_ANCHORS = (
    "technex", "tech nex", "techneks", "svpcet", "pallotti", "event", "events",
    "festival", "fest", "round", "rounds", "venue", "coordinator", "coordinators",
    "mentor", "mentors", "faculty", "register", "registration", "fee", "fees",
    "prize", "prizes", "hackathon", "datathon", "competition", "workshop",
    "workshops", "schedule", "team size", "tell me about", "what is",
    "टेकनेक्स", "टेक्नेक्स", "इवेंट", "फेस्ट", "पलोटी", "राउंड", "वेन्यू",
    "कोऑर्डिनेटर", "फीस", "प्राइज", "रजिस्ट्रेशन", "बताओ", "बताइए", "क्या है",
)

# Multi-word or distinctive aliases that are safe even without explicit anchor words
UNAMBIGUOUS_SINGLE_ALIASES = {
    "technex", "tech nex", "techneks", "svpcet", "hackathon", "hack a thon",
    "envision", "en vision", "invision", "n vision", "n-vision", "emvision",
    "robosumo", "techquest", "bizcon", "designx",
    "टेकनेक्स", "टेक्नेक्स", "हैकथॉन", "एनविज़न", "एनविजन", "इनविज़न",
    "रोबो सूमो", "टेकक्वेस्ट", "बिज़कॉन", "डिज़ाइनएक्स स्टूडियो",
}

_NEGATIVE_VISION_RE = re.compile(r"\b(?:in|an|and)\s+vision\s+(?:of|for|care|loss|board)\b", re.IGNORECASE)


def correct_vocabulary(text: str) -> str:
    """Apply safe event-name and person-name corrections with context awareness."""
    if not text:
        return text

    norm = text.lower()
    has_context = any(anchor in norm for anchor in DOMAIN_ANCHORS)
    has_negative_vision = bool(_NEGATIVE_VISION_RE.search(text))

    short_ambiguous_terms = {
        "in vision", "an vision", "and vision", "वीज़न",
        "vortex", "overdrive", "over drive", "coastal class", "design x",
    }

    corrected = text
    replacements: list[tuple[str, str]] = []
    for official_name, aliases in VOCABULARY.items():
        for alias in aliases:
            if alias == official_name:
                continue
            alias_lower = alias.lower()
            if alias_lower in {"in vision", "an vision", "and vision"} and has_negative_vision:
                continue

            is_unambiguous = alias_lower in UNAMBIGUOUS_SINGLE_ALIASES or len(alias.split()) >= 3
            if alias_lower in short_ambiguous_terms:
                is_unambiguous = False

            if not is_unambiguous and not has_context:
                continue
            replacements.append((alias, official_name))

    replacements.sort(key=lambda item: len(item[0]), reverse=True)
    for alias, official_name in replacements:
        pattern = re.compile(rf"(?<!\w){re.escape(alias)}(?!\w)", re.IGNORECASE)
        corrected = pattern.sub(official_name, corrected)

    person_replacements: list[tuple[str, str]] = []
    for official_name, aliases in PEOPLE.items():
        person_replacements.extend(
            (alias, official_name)
            for alias in aliases
            if alias != official_name
        )
    person_replacements.sort(key=lambda item: len(item[0]), reverse=True)
    for alias, official_name in person_replacements:
        pattern = re.compile(rf"(?<!\w){re.escape(alias)}(?!\w)", re.IGNORECASE)
        corrected = pattern.sub(official_name, corrected)

    return corrected
