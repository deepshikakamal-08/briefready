"""End-to-end review pipeline. Pure Python, so it can be tested without a server."""
from typing import Callable

from .brief import build_brief
from .checklists import TYPES, detect_type
from .language import detect_language
from .llm import LLMError, extract
from .questions import build_questions
from .redact import redact
from .rules import find_explicit_dates, find_injection, find_vague_terms
from .verifier import verify, verify_vague_phrases

MAX_CHARS = 5000
MIN_CHARS = 10
REPLY_SEPARATOR = "\n\n--- Client's reply ---\n"


MIN_WORDS = 3
NOT_A_REQUEST = ("This doesn't look like a client request yet. Please paste at least one sentence "
                 "from the client describing the work.")


class InputError(ValueError):
    pass


def word_count(text: str) -> int:
    """Words that contain at least one letter (any script). Emojis, numbers and symbols alone don't count."""
    return sum(any(c.isalpha() for c in tok) for tok in text.split())


def rule_only_items(text: str) -> list[dict]:
    """Used when no AI is available: explicit dates are the only facts we can confirm safely."""
    return [{"field": "deadline", "value": f"Deadline: {d['text']}", "status": "confirmed", "quote": d["text"]}
            for d in find_explicit_dates(text)]


def _sentences_with(text: str, hits: list[dict]) -> list[tuple[int, int]]:
    """Sentence spans (split on . ! ? newline) that contain an injection hit."""
    spans, start = [], 0
    for i, ch in enumerate(text):
        if ch in ".!?\n":
            spans.append((start, i + 1))
            start = i + 1
    spans.append((start, len(text)))
    return [(a, b) for a, b in spans if any(h["start"] < b and h["end"] > a for h in hits)]


def review(text: str, project_type: str | None = None,
           llm: Callable[[str], tuple[dict, str]] = extract, reply: str | None = None) -> dict:
    if text is None or len(text.strip()) < MIN_CHARS:
        raise InputError("Please paste a client request (at least a few words).")
    if len(text) > MAX_CHARS:
        raise InputError(f"Please paste one request of at most {MAX_CHARS} characters.")
    if word_count(text) < MIN_WORDS:
        raise InputError(NOT_A_REQUEST)
    if reply is not None and reply.strip():
        if len(reply) > MAX_CHARS:
            raise InputError(f"Please paste a client reply of at most {MAX_CHARS} characters.")
        full = text.strip() + REPLY_SEPARATOR + reply.strip()
    else:
        full = text.strip()

    masked, redactions = redact(full)
    injection = find_injection(masked)
    vague = find_vague_terms(masked)
    detected, score = detect_type(masked)

    mode, provider, notice = "ai", None, None
    try:
        data, provider = llm(masked)
        raw_items = data.get("items", [])
        model_type = data.get("project_type")
        vague = verify_vague_phrases(masked, data.get("vague_phrases"), vague)
    except LLMError:
        mode = "rule_only"
        notice = ("The AI service is unavailable right now, so this is a limited review from our rules: "
                  "vague words, explicit dates and missing decisions. Nothing has been guessed.")
        raw_items, model_type = rule_only_items(masked), None

    if project_type in TYPES:
        ptype = project_type
    elif score == 0 and model_type in TYPES:
        ptype = model_type
    else:
        ptype = detected

    checked = verify(masked, ptype, raw_items, vague)
    items = checked["items"]
    # Anything quoted from a sentence that tries to instruct the AI is never trusted as Confirmed.
    for sent_start, sent_end in _sentences_with(masked, injection):
        for it in items:
            if it["status"] == "confirmed" and it["start"] < sent_end and it["end"] > sent_start:
                it["status"] = "unclear"
                it["note"] = "; ".join(filter(None, [it.get("note"), "comes from text that tries to instruct the AI"]))
    return {
        "mode": mode,
        "provider": provider,
        "notice": notice,
        "project_type": ptype,
        "project_type_label": TYPES[ptype]["label"],
        "text": masked,
        "redactions": redactions,
        "language": detect_language(text),
        "has_reply": REPLY_SEPARATOR in masked,
        "injection": injection,
        "injection_notice": ("This request contains text that tries to instruct the AI "
                             f"(e.g. \"{injection[0]['text']}\"). It was treated as plain text: "
                             "only requirements with verified quotes are shown.") if injection else None,
        "items": items,
        "missing": checked["missing"],
        "rejected": checked["rejected"],
        "questions": build_questions(ptype, items, checked["missing"]),
        "brief": build_brief(ptype, items),
        "stats": {
            "confirmed": sum(it["status"] == "confirmed" for it in items),
            "unclear": sum(it["status"] == "unclear" for it in items),
            "missing": len(checked["missing"]),
            "rejected": len(checked["rejected"]),
        },
    }
