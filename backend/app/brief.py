"""Editable brief + deliverables checklist built ONLY from Confirmed items."""
from .checklists import fields_for, GENERIC_EXTRA_FIELDS, TYPES

TBC = "To be confirmed"
DELIVERABLE_FIELDS = {"pages", "features", "deliverables", "platforms", "length", "quantity", "frequency",
                      "metrics", "scope", "concepts", "formats", "topics"}


def build_brief(ptype: str, items: list[dict]) -> dict:
    fields = fields_for(ptype)
    sections = []
    for fid, (label, _q, _r) in fields.items():
        confirmed = [it for it in items if it["field"] == fid and it["status"] == "confirmed"]
        unclear = [it for it in items if it["field"] == fid and it["status"] == "unclear"]
        if confirmed:
            value, status = "; ".join(it["value"] for it in confirmed), "confirmed"
        else:
            value, status = TBC, ("unclear" if unclear else "missing")
        sections.append({
            "field": fid, "label": label, "value": value, "status": status,
            "source": [it["quote"] for it in confirmed],
            "client_said": [it["quote"] for it in unclear],
        })
    extra = [it for it in items if it["field"] in GENERIC_EXTRA_FIELDS and it["status"] == "confirmed"]
    if extra:
        sections.append({"field": "other", "label": "Other confirmed details",
                         "value": "; ".join(it["value"] for it in extra), "status": "confirmed",
                         "source": [it["quote"] for it in extra], "client_said": []})

    checklist = [{"text": it["value"], "quote": it["quote"]} for it in items
                 if it["status"] == "confirmed" and (it["field"] in DELIVERABLE_FIELDS or it["field"] in GENERIC_EXTRA_FIELDS)]
    return {
        "title": f"Project brief: {TYPES.get(ptype, TYPES['general'])['label']}",
        "sections": sections,
        "checklist": checklist,
        "checklist_note": None if checklist else "No deliverables were stated clearly. Confirm the scope with the client.",
    }
