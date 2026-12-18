import re

# Official names and tightly scoped transcription variants.
VOCABULARY: dict[str, list[str]] = {
    "TECHNEX": [
        "technex", "tech nex", "tech-nex", "techneks", "techniks", "technics",
        "tech next", "tech necks",
    ],
    "SVPCET": [
        "svpcet", "s v p c e t", "svp cet", "sv p c e t",
    ],
    "Hack The Hardware": [
        "hack the hardware", "hack hardware", "hack the hard ware",
        "hack a hardware",
    ],
    "Hackathon": [
        "hackathon", "hack a thon", "hack a thorn",
    ],
    "Envision": [
        "envision", "en vision", "en-vision", "invision", "in vision", "n vision",
        "n-vision", "an vision", "and vision", "emvision",
    ],
    "Vortex": [
        "vortex", "war tex", "vore tex",
    ],
    "Gamers Conquest 3.0": [
        "gamers conquest 3.0", "gamers conquest 3 point 0", "gamers conquest",
        "gamer conquest", "gamer's conquest", "gamers contest",
    ],
    "APEX CTF": [
        "apex ctf", "apex c t f", "apex see tf", "apx ctf",
    ],
    "BIZCON 2026": [
        "bizcon 2026", "bizcon", "biz con", "biscon", "biz corn",
    ],
    "Coastal Clash 3.0": [
        "coastal clash 3.0", "coastal clash 3 point 0", "coastal clash",
        "costal clash", "coastal class",
    ],
    "Robo Sumo": [
        "robo sumo", "robosumo", "robot sumo",
    ],
    "Overdrive": [
        "overdrive", "over drive",
    ],
    "TECHQUEST 2k26": [
        "techquest 2k26", "tech quest 2k26", "techquest 2026", "tech quest 2026",
        "techquest", "tech quest",
    ],
    "Agentic Arena": [
        "agentic arena", "agentic ai arena", "agent arena",
    ],
    "DesignX Studio": [
        "designx studio", "design x studio", "design next studio",
        "designs studio", "designx", "design x",
    ],
}

PEOPLE: dict[str, list[str]] = {
    "Paul Chandrankunnel": ["paul chandrankunnel", "fr paul chandrankunnel"],
    "Prashant B. Maheshwary": ["prashant maheshwary", "prashant b maheshwary"],
    "Shankar G. Gadhve": ["shankar gadhve", "shankar g gadhve", "shankar gadve"],
    "Deepali K. Borakhede": [
        "deepali borakhede", "deepali k borakhede", "deepali borakhade",
    ],
    "Suyog U. Dhote": ["suyog dhote", "suyog u dhote"],
    "Vaibhav Varma": ["vaibhav varma", "vaibhav verma"],
    "Kartik Rao Barnala": ["kartik rao barnala", "kartik rao"],
    "Gunjan Dhore": ["gunjan dhore"],
    "Bhumika Verma": ["bhumika verma"],
    "Kelvin Cherian": ["kelvin cherian"],
    "Om Gawande": ["om gawande"],
    "Lalit Rathod": ["lalit rathod"],
    "Kevin Fernandes": ["kevin fernandes"],
    "Dhanshri Wanjari": ["dhanshri wanjari"],
    "Swadhin Upadhyay": ["swadhin upadhyay"],
    "Yug Thakur": ["yug thakur"],
    "Vedant Ghatole": ["vedant ghatole"],
    "Arpit Kharwade": ["arpit kharwade"],
    "Shravani Bobde": ["shravani bobde"],
    "Vedant Bhaganagare": ["vedant bhaganagare"],
    "Arpit Tiwari": ["arpit tiwari"],
    "Tanushri Kalaskar": ["tanushri kalaskar"],
    "Abhinav Singh": ["abhinav singh"],
    "Yash Lute": ["yash lute"],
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
)

# Multi-word or distinctive aliases that are safe even without explicit anchor words
UNAMBIGUOUS_SINGLE_ALIASES = {
    "technex", "tech nex", "techneks", "svpcet", "hackathon", "hack a thon",
    "envision", "en vision", "invision", "n vision", "n-vision", "emvision",
    "robosumo", "techquest", "bizcon", "designx",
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
        "in vision", "an vision", "and vision",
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
