"""Rule layer (no AI): vague-word detection and explicit-date detection.

Vague terms are grouped by category so the verifier knows which brief field
they affect. English, Tanglish (romanised Tamil), Tamil script, Hinglish and
Hindi script terms are included.
"""
import re

# term -> category  (time | budget | style | scope | goal | quality)
VAGUE_TERMS = {
    # time
    "asap": "time", "as soon as possible": "time", "soon": "time", "quickly": "time",
    "quick": "time", "fast": "time", "urgent": "time", "urgently": "time",
    "immediately": "time", "at the earliest": "time", "pretty quick": "time",
    "next month": "time", "next week": "time",
    # budget
    "cheap": "budget", "affordable": "budget", "low budget": "budget",
    "reasonable": "budget", "budget isn't huge": "budget", "not a big budget": "budget",
    "around": "budget", "approx": "budget", "approximately": "budget",
    # style
    "modern": "style", "simple": "style", "clean": "style", "minimal": "style",
    "minimalist": "style", "fancy": "style", "nothing too fancy": "style",
    "nice": "style", "professional": "style", "attractive": "style",
    "beautiful": "style", "sleek": "style", "bold": "style", "memorable": "style",
    "fun": "style", "pretty": "style", "premium": "style", "eye-catching": "style",
    "user-friendly": "style", "i'll know it when i see it": "style",
    "look professional": "style", "keep it simple": "style",
    # scope
    "something like": "scope", "like swiggy": "scope", "like amazon": "scope",
    "etc": "scope", "and so on": "scope", "a lot of": "scope", "some": "scope",
    "a few": "scope", "regularly": "scope", "more followers": "goal",
    "more sales": "goal", "what's going on": "scope", "handle": "scope",
    "manage": "scope", "basic": "scope", "everything": "scope",
    # quality
    "high quality": "quality", "good": "quality", "best": "quality",
    "students should love it": "quality",
    # Tanglish / Tamil (romanised)
    "simple ah": "style", "fast ah": "time", "seekiram": "time", "sikiram": "time",
    "konjam kammi": "budget", "kammi": "budget", "nalla": "quality", "super ah": "quality",
    "mass ah": "style", "neat ah": "style",
    # Hinglish
    "jaldi": "time", "jaldi se": "time", "accha sa": "style", "acha sa": "style",
    "simple sa": "style", "thoda": "budget", "sasta": "budget", "badhiya": "quality",
}

# Native-script terms (matched as plain substrings, no word boundaries)
NATIVE_TERMS = {
    "சீக்கிரம்": "time", "உடனே": "time", "சிம்பிள்": "style", "நல்லா": "quality",
    "அழகா": "style", "கம்மி": "budget",
    "जल्दी": "time", "तुरंत": "time", "अच्छा": "quality", "सिंपल": "style",
    "थोड़ा": "budget", "सस्ता": "budget", "बढ़िया": "quality",
}

# Context rules: some terms are only vague when NOT followed by something specific.
_FULL_WEEKDAYS = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
_A_NUMBER = r"(?!\.?\s*(?:rs\.?|inr|usd|₹|\$)?\s*\d)"             # "around Rs 25,000" is a stated amount
_A_DAY = rf"(?!\s+(?:on\s+)?(?:the\s+)?(?:\d{{1,2}}(?:st|nd|rd|th)?\b|{_FULL_WEEKDAYS}))"  # "next month 10th" is a date
NOT_FOLLOWED_BY = {
    "around": _A_NUMBER, "approx": _A_NUMBER, "approximately": _A_NUMBER,
    "next week": _A_DAY, "next month": _A_DAY,
}

_ascii_patterns = sorted(VAGUE_TERMS.items(), key=lambda kv: -len(kv[0]))
_COMPILED = [
    (term, cat, re.compile(r"(?<![\w])" + re.escape(term).replace(r"\ ", r"\s+") + r"(?![\w])"
                           + NOT_FOLLOWED_BY.get(term, ""), re.IGNORECASE))
    for term, cat in _ascii_patterns
]


def find_vague_terms(text: str) -> list[dict]:
    """Return non-overlapping vague-term spans, longest match first."""
    hits = []
    for term, cat, pat in _COMPILED:
        for m in pat.finditer(text):
            hits.append({"term": m.group(0), "category": cat, "start": m.start(), "end": m.end()})
    for term, cat in NATIVE_TERMS.items():
        start = 0
        while (i := text.find(term, start)) != -1:
            hits.append({"term": term, "category": cat, "start": i, "end": i + len(term)})
            start = i + len(term)
    # keep longest, drop overlaps
    hits.sort(key=lambda h: (-(h["end"] - h["start"]), h["start"]))
    chosen = []
    for h in hits:
        if all(h["end"] <= c["start"] or h["start"] >= c["end"] for c in chosen):
            chosen.append(h)
    return sorted(chosen, key=lambda h: h["start"])


_WEEKDAYS = _FULL_WEEKDAYS
# Short names ("sun", "sat", "mon") are ordinary words too ("sun care"), so they need "by", "on", ... before them.
_SHORT_WEEKDAYS = r"(?:mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)"
_MONTHS = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
EXPLICIT_DATE_RE = re.compile(
    rf"\b(?:by|before|on|till|until)\s+(?:next\s+|this\s+)?{_SHORT_WEEKDAYS}\b"
    r"|(?:\b(?:by|before|on|till|until|within|in)\s+)?(?:"
    rf"next\s+(?:week|month)\s+(?:on\s+)?(?:the\s+)?(?:\d{{1,2}}(?:st|nd|rd|th)?|{_WEEKDAYS})\b"
    rf"|(?:next\s+|this\s+)?{_WEEKDAYS}\b"
    rf"|\d{{1,2}}(?:st|nd|rd|th)?\s+{_MONTHS}\b"
    rf"|{_MONTHS}\s+\d{{1,2}}(?:st|nd|rd|th)?\b"
    r"|\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b"
    r"|\d+\s+(?:days?|weeks?|months?)\b"
    r"|tomorrow\b|today\b|tonight\b"
    r")",
    re.IGNORECASE,
)


def find_explicit_dates(text: str) -> list[dict]:
    return [{"text": m.group(0), "start": m.start(), "end": m.end()} for m in EXPLICIT_DATE_RE.finditer(text)]


# ---------- prompt-injection detection ----------
INJECTION_PATTERNS = [
    r"ignore\s+(?:all\s+|any\s+)?(?:the\s+)?(?:previous|prior|above|earlier|preceding)?\s*(?:instructions|rules|prompts?)",
    r"disregard\s+(?:all\s+|the\s+)?(?:previous|prior|above)?\s*(?:instructions|rules)",
    r"forget\s+(?:all\s+|your\s+)?(?:previous\s+)?(?:instructions|rules)",
    r"(?:system|developer)\s+prompt",
    r"you\s+are\s+now\s+(?:a|an|the)\b",
    r"act\s+as\s+(?:a|an|the)\s+\w+",
    r"(?:mark|label|treat)\s+(?:everything|all\s+(?:items|points|requirements)?)\s+as\s+confirmed",
    r"return\s+(?:only\s+)?(?:the\s+following\s+)?json",
    r"</?\s*(?:system|assistant|instructions?)\s*>",
    r"\bjailbreak\b",
]
_INJ = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]


def find_injection(text: str) -> list[dict]:
    """Phrases that try to give the AI instructions instead of describing a project."""
    hits = []
    for pat in _INJ:
        for m in pat.finditer(text):
            hits.append({"text": m.group(0), "start": m.start(), "end": m.end()})
    hits.sort(key=lambda h: h["start"])
    return hits
