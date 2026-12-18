"""Client questions, ranked by dispute risk. Deterministic templates, no AI."""
from .checklists import fields_for

PRIORITY = {3: "High", 2: "Medium", 1: "Low"}
MAX_QUESTIONS = 7


def build_questions(ptype: str, items: list[dict], missing: list[dict]) -> list[dict]:
    fields = fields_for(ptype)
    by_field: dict[str, dict] = {}

    for it in items:
        if it["status"] != "unclear" or it["field"] in by_field:
            continue
        if it["field"] == "other":
            continue  # no checklist field to ask about, so the only possible question is a vague "Could you clarify this?"
        if any(o["field"] == it["field"] and o["status"] == "confirmed" for o in items):
            continue  # already answered elsewhere in the request
        label, base_q, risk = fields.get(it["field"], (it["field_label"], "Could you clarify this?", 1))
        by_field[it["field"]] = {
            "field": it["field"], "kind": "unclear", "risk": risk,
            "text": f'You mentioned "{it["quote"]}". {base_q}',
            "reason": f"{label} is mentioned but vague",
        }
    for m in missing:
        if m["field"] in by_field:
            continue
        by_field[m["field"]] = {
            "field": m["field"], "kind": "missing", "risk": m["risk"],
            "text": m["question"], "reason": f"{m['label']} is not mentioned",
        }

    ranked = sorted(by_field.values(), key=lambda q: (-q["risk"], q["kind"] != "unclear"))
    out = []
    for i, q in enumerate(ranked, 1):
        q["id"] = f"q{i}"
        q["priority"] = PRIORITY.get(q["risk"], "Low")
        q["included"] = i <= MAX_QUESTIONS
        out.append(q)
    return out
