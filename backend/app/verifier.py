"""The verifier: deterministic code that decides what the brief may trust.

Rules
1. An item's quote must really exist in the request (exact, or fuzzy >= 90%).
   Otherwise the item is REJECTED and never reaches the brief.
2. Numbers, weekdays and months in an item's value must appear in its quote.
   Otherwise it is downgraded to Unclear (the model added detail).
3. If a quote overlaps a vague term found by the rule layer, it is Unclear.
4. Vague terms not covered by any item become Unclear items themselves.
   Vague terms come from the rule layer and, optionally, from the AI: an AI vague
   phrase is kept only if it is found in the request (see verify_vague_phrases).
5. Missing = checklist fields with no verified item. Computed here, not by AI.
"""
import re
from difflib import SequenceMatcher

from .checklists import fields_for, field_for_category, GENERIC_EXTRA_FIELDS

try:
    from rapidfuzz import fuzz as _rf_fuzz
except ImportError:  # pragma: no cover - rapidfuzz is in requirements.txt
    _rf_fuzz = None

FUZZY_THRESHOLD = 90

_QUOTE_CHARS = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-"})
_NUM_RE = re.compile(r"\d+(?:[.,]\d+)*")
_DATEWORD_RE = re.compile(r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|june|july|august|september|october|november|december)\b", re.I)


def _norm_chars(s: str) -> str:
    return s.translate(_QUOTE_CHARS)


def locate_quote(text: str, quote: str) -> tuple[int, int, int] | None:
    """Return (start, end, score) of the quote inside text, or None."""
    q = _norm_chars(quote).strip().strip('"').strip("'").strip()
    if len(q) < 2:
        return None
    t = _norm_chars(text)
    tokens = q.split()
    pattern = r"\s+".join(re.escape(tok) for tok in tokens)
    m = re.search(pattern, t, re.IGNORECASE)
    if m:
        return m.start(), m.end(), 100
    return _fuzzy_locate(t, q)


def _fuzzy_locate(t: str, q: str) -> tuple[int, int, int] | None:
    words = [(m.start(), m.end()) for m in re.finditer(r"\S+", t)]
    nq = len(q.split())
    if not words or nq == 0:
        return None
    ql = q.lower()
    best = None
    for size in {max(1, nq - 1), nq, nq + 1}:
        for i in range(0, max(1, len(words) - size + 1)):
            s, e = words[i][0], words[min(i + size, len(words)) - 1][1]
            window = t[s:e].lower()
            if _rf_fuzz:
                score = _rf_fuzz.ratio(window, ql)
            else:
                score = SequenceMatcher(None, window, ql).ratio() * 100
            if best is None or score > best[2]:
                best = (s, e, int(score))
    if best and best[2] >= FUZZY_THRESHOLD:
        return best
    return None


# A quote can only fill these fields if it actually talks about them.
# Otherwise the item is kept, but filed under "other" so the field stays Missing.
FIELD_EVIDENCE = {
    "pages": re.compile(r"\d|\bpages?\b|\bhome\b|\babout\b|\bcontact\b|\bmenu\b|\bservices?\b|\bgallery\b|\bblog\b|\bshop\b|\bfaq\b|\bportfolio\b", re.I),
    "budget": re.compile(r"\d|budget|rs\.?|₹|inr|lakh|\bk\b|cost|price|pay|cheap|afford|kammi|sasta", re.I),
    "deadline": re.compile(r"\d|soon|asap|urgent|quick|fast|week|month|day|today|tomorrow|tonight|deadline|launch|before|by\s|monday|tuesday|wednesday|thursday|friday|saturday|sunday|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|seekiram|jaldi|சீக்கிரம்|जल्दी", re.I),
    "quantity": re.compile(r"\d|one|two|three|four|five|six|seven|eight|nine|ten|few|some|many|several|series|each|per", re.I),
    "revisions": re.compile(r"revision|change|round|edit|correction|iteration", re.I),
    "hosting": re.compile(r"host|domain|server|deploy|\.com|\.in", re.I),
}


def _numbers(s: str) -> set[str]:
    return {n.replace(",", "") for n in _NUM_RE.findall(s)}


def _datewords(s: str) -> set[str]:
    return {w.lower() for w in _DATEWORD_RE.findall(s)}


AI_VAGUE_KIND = {"style": "style", "time": "time", "money": "budget", "comparison": "scope", "scope": "scope"}
MAX_VAGUE_WORDS = 6  # a whole sentence is not a vague phrase; it would turn clear facts in it Unclear


def verify_vague_phrases(text: str, phrases, rule_vague: list[dict]) -> list[dict]:
    """Merge AI-proposed vague phrases into the rule-found vague terms.

    A phrase is kept only if its quote is found in the request (same logic as item quotes),
    and only if it doesn't overlap a term that is already flagged (no duplicates).
    """
    merged = list(rule_vague)
    for p in phrases if isinstance(phrases, list) else []:
        phrase = str(p.get("phrase", "") if isinstance(p, dict) else p).strip()
        kind = str(p.get("kind", "")).strip().lower() if isinstance(p, dict) else ""
        if not phrase or len(phrase.split()) > MAX_VAGUE_WORDS:
            continue
        loc = locate_quote(text, phrase)
        if loc is None:
            continue  # invented: not in the request
        start, end, _ = loc
        if any(not (end <= v["start"] or start >= v["end"]) for v in merged):
            continue  # already flagged
        merged.append({"term": text[start:end], "category": AI_VAGUE_KIND.get(kind, "quality"),
                       "start": start, "end": end, "source": "ai"})
    return sorted(merged, key=lambda v: v["start"])


def verify(text: str, ptype: str, raw_items: list[dict], vague: list[dict]) -> dict:
    fields = fields_for(ptype)
    allowed = set(fields) | set(GENERIC_EXTRA_FIELDS)
    items, rejected = [], []
    seen = set()

    for raw in raw_items:
        field = str(raw.get("field", "")).strip().lower()
        value = str(raw.get("value", "")).strip()
        status = str(raw.get("status", "")).strip().lower()
        quote = str(raw.get("quote", "")).strip()
        if not value or not quote:
            rejected.append({"field": field, "value": value, "quote": quote, "reason": "no quote given"})
            continue
        loc = locate_quote(text, quote)
        if loc is None:
            rejected.append({"field": field, "value": value, "quote": quote, "reason": "quote not found in the request"})
            continue
        start, end, score = loc
        if field not in allowed:
            field = "other"
        notes_pre = []
        ev = FIELD_EVIDENCE.get(field)
        if ev and not ev.search(text[start:end]):
            notes_pre.append(f"filed under Other: the quote doesn't mention {field}")
            field = "other"
        if status not in ("confirmed", "unclear"):
            status = "unclear"
        notes = list(notes_pre)
        span_text = text[start:end]
        extra_nums = _numbers(value) - _numbers(span_text)
        extra_dates = _datewords(value) - _datewords(span_text)
        if status == "confirmed" and (extra_nums or extra_dates):
            status = "unclear"
            notes.append("the AI's wording added details not in the quote")
        overlapping = [v for v in vague if not (v["end"] <= start or v["start"] >= end)]
        if overlapping:
            if status == "confirmed":
                notes.append("contains vague wording")
            status = "unclear"
        key = (field, start, end)
        if key in seen:
            continue
        seen.add(key)
        items.append({
            "field": field, "value": value, "status": status, "quote": span_text,
            "start": start, "end": end, "match": score,
            "vague_terms": [v["term"] for v in overlapping], "note": "; ".join(notes),
        })

    # Uncovered vague terms become Unclear items of their own
    for v in vague:
        if any(not (v["end"] <= it["start"] or v["start"] >= it["end"]) for it in items):
            continue
        f = field_for_category(ptype, v["category"])
        items.append({
            "field": f, "value": f'"{v["term"]}" is vague', "status": "unclear", "quote": v["term"],
            "start": v["start"], "end": v["end"], "match": 100, "vague_terms": [v["term"]],
            "note": "flagged as vague by the AI; the phrase is in the request" if v.get("source") == "ai"
                    else "flagged by the vague-word rules",
        })

    items.sort(key=lambda it: it["start"])
    for i, it in enumerate(items, 1):
        it["id"] = f"i{i}"
        it["field_label"] = fields.get(it["field"], (GENERIC_EXTRA_FIELDS.get(it["field"], it["field"].title()),))[0]

    covered = {it["field"] for it in items}
    missing = [
        {"field": fid, "label": spec[0], "question": spec[1], "risk": spec[2]}
        for fid, spec in fields.items() if fid not in covered
    ]
    return {"items": items, "missing": missing, "rejected": rejected}
