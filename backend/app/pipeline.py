"""End-to-end review pipeline. Pure Python, so it can be tested without a server."""
from typing import Callable

from .brief import build_brief
from .checklists import TYPES, detect_type
from .llm import LLMError, extract
from .questions import build_questions
from .redact import redact
from .rules import find_explicit_dates, find_vague_terms
from .verifier import verify

MAX_CHARS = 5000
MIN_CHARS = 10


class InputError(ValueError):
    pass


def rule_only_items(text: str) -> list[dict]:
    """Used when no AI is available: explicit dates are the only facts we can confirm safely."""
    return [{"field": "deadline", "value": f"Deadline: {d['text']}", "status": "confirmed", "quote": d["text"]}
            for d in find_explicit_dates(text)]


def review(text: str, project_type: str | None = None,
           llm: Callable[[str], tuple[dict, str]] = extract) -> dict:
    if text is None or len(text.strip()) < MIN_CHARS:
        raise InputError("Please paste a client request (at least a few words).")
    if len(text) > MAX_CHARS:
        raise InputError(f"Please paste one request of at most {MAX_CHARS} characters.")

    masked, redactions = redact(text.strip())
    vague = find_vague_terms(masked)
    detected, score = detect_type(masked)

    mode, provider, notice = "ai", None, None
    try:
        data, provider = llm(masked)
        raw_items = data.get("items", [])
        model_type = data.get("project_type")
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
    return {
        "mode": mode,
        "provider": provider,
        "notice": notice,
        "project_type": ptype,
        "project_type_label": TYPES[ptype]["label"],
        "text": masked,
        "redactions": redactions,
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
