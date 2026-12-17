"""Detect the language a client request is written in (no AI).

Returns one of: en, ta (Tamil script), hi (Hindi/Devanagari script),
tanglish (Tamil in Latin letters), hinglish (Hindi in Latin letters).
"""
import re

LANGUAGES = {
    "en": "English",
    "ta": "Tamil",
    "hi": "Hindi",
    "tanglish": "Tanglish (Tamil in English letters)",
    "hinglish": "Hinglish (Hindi in English letters)",
}

TAMIL_SCRIPT = re.compile(r"[\u0B80-\u0BFF]")
DEVANAGARI = re.compile(r"[\u0900-\u097F]")

TANGLISH_MARKERS = {
    "venum", "vendum", "panni", "pannunga", "panna", "pannanum", "mudichidunga", "mudikkanum", "seekiram",
    "sikiram", "konjam", "kammi", "dhan", "than", "podhum", "pothum", "enna", "epdi", "eppadi", "sollunga",
    "iruku", "irukku", "irundha", "illa", "illai", "aagum", "aaga", "namma", "en", "unga", "enga", "ku",
    "oru", "romba", "nalla", "kudunga", "anupunga", "paathukonga", "macha", "da", "ah", "la",
}
HINGLISH_MARKERS = {
    "chahiye", "hai", "hain", "nahi", "nahin", "kya", "karna", "karo", "kar", "jaldi", "thoda", "bhai",
    "mujhe", "humko", "hum", "aap", "apna", "mera", "meri", "ke", "ki", "ko", "sath", "saath", "tak",
    "wala", "wali", "bana", "banana", "banao", "dena", "sakte", "accha", "acha", "badhiya", "sasta", "kitna",
}
# words that are also common English, so they only count as weak evidence
WEAK = {"en", "ku", "da", "ah", "la", "than", "oru", "ke", "ki", "ko", "hai", "kar", "tak", "hum", "aap"}

_WORD = re.compile(r"[a-z]+")


def detect_language(text: str) -> dict:
    ta = len(TAMIL_SCRIPT.findall(text))
    hi = len(DEVANAGARI.findall(text))
    if ta >= 3 and ta >= hi:
        code = "ta"
    elif hi >= 3:
        code = "hi"
    else:
        words = _WORD.findall(text.lower())

        def score(markers):
            return sum(0.5 if w in WEAK else 1.0 for w in words if w in markers)

        t, h = score(TANGLISH_MARKERS), score(HINGLISH_MARKERS)
        if t >= 2 and t >= h:
            code = "tanglish"
        elif h >= 2:
            code = "hinglish"
        else:
            code = "en"
    return {"code": code, "label": LANGUAGES[code]}
