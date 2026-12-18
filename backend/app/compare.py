"""'Plain AI vs BriefReady': show what an ordinary AI brief would claim.

We ask the same model for a brief the way most people would ("write a project
brief"), with NO quoting rules. Then we check each statement against the
client's actual words. Statements whose key words or numbers are not in the
request are marked "Not in the request".

This is a heuristic check (word overlap), shown for comparison only; the real
BriefReady pipeline uses exact quote verification.
"""
import re
from typing import Callable

from .llm import LLMError, chat_json
from .redact import redact

PLAIN_PROMPT = ("You are a helpful assistant. Turn this client request into a complete, professional project brief "
                "for a freelancer. Return JSON: {\"brief\": [{\"section\": string, \"statement\": string}]} "
                "with 8-15 short statements.")

STOP = set("""a an the and or but if then than that this these those to of in on for with by from at as is are was were be been
being it its into about over under your our their his her they them we you i me my mine yours ours will would should could can
may might must shall do does did done have has had not no yes all any each every some such very more most less least also just
only other same own so too both either neither nor per via etc include includes including provide provides provided ensure
project brief client freelancer deliver delivery deliverable deliverables need needs needed want wants wanted required
requirement requirements must-have should-have where when what which while there able allow allows using
through within without like well make made help based""".split())

_WORD = re.compile(r"[A-Za-z஀-௿ऀ-ॿ][A-Za-z஀-௿ऀ-ॿ'-]+")
_NUM = re.compile(r"\d+(?:[.,]\d+)*")


def _stem(w: str) -> str:
    w = w.lower().strip("'-")
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > 5 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def check_statement(statement: str, request: str) -> dict:
    req_words = {_stem(w) for w in _WORD.findall(request)}
    req_prefix = {w[:5] for w in req_words if len(w) >= 5}
    req_nums = {n.replace(",", "") for n in _NUM.findall(request)}

    nums = {n.replace(",", "") for n in _NUM.findall(statement)}
    new_nums = sorted(nums - req_nums)
    words = [w for w in _WORD.findall(statement) if len(w) >= 4 and w.lower() not in STOP]
    missing = [w for w in words if _stem(w) not in req_words and _stem(w)[:5] not in req_prefix]
    support = 1.0 if not words else 1 - len(missing) / len(words)

    if new_nums or support < 0.5:
        verdict = "not_in_request"
    elif support < 0.8:
        verdict = "partly"
    else:
        verdict = "supported"
    return {"verdict": verdict, "support": round(support, 2), "new_numbers": new_nums, "unmatched_words": missing[:6]}


NO_USABLE_BRIEF = "The plain AI didn't return a usable brief this time. Try Run again."


def _statements(data, masked: str) -> list[dict]:
    """Checked statements from the plain AI's JSON; a statement needs at least one real word ("..." is not one)."""
    rows = []
    for entry in data.get("brief", []) if isinstance(data, dict) else []:
        st = str(entry.get("statement", "")).strip() if isinstance(entry, dict) else str(entry).strip()
        if not _WORD.search(st):
            continue
        sec = str(entry.get("section", "")).strip() if isinstance(entry, dict) else ""
        rows.append({"section": sec, "statement": st, **check_statement(st, masked)})
    return rows


def compare(text: str, llm: Callable[[list[dict]], tuple[dict, str]] | None = None) -> dict:
    masked, _ = redact(text.strip())
    call = llm or (lambda msgs: chat_json(msgs))
    messages = [{"role": "system", "content": PLAIN_PROMPT}, {"role": "user", "content": masked}]
    rows, provider = [], None
    for _ in range(2):  # an empty brief happens now and then: retry once before giving up
        try:
            data, provider = call(messages)
        except LLMError:
            return {"available": False, "message": "The AI service is unavailable right now, so the live comparison can't run."}
        rows = _statements(data, masked)
        if rows:
            break
    if not rows:
        return {"available": False, "message": NO_USABLE_BRIEF}
    not_in = sum(r["verdict"] == "not_in_request" for r in rows)
    return {"available": True, "provider": provider, "statements": rows, "total": len(rows),
            "not_in_request": not_in, "partly": sum(r["verdict"] == "partly" for r in rows)}
