"""Evaluate BriefReady on the hand-labelled eval/testset.json.

Usage (from the repo root):
    python eval/run_eval.py                           # real AI (needs backend/.env)
    python eval/run_eval.py --rules                   # rule-only mode, no API calls
    python eval/run_eval.py --rules --label "Before fixes"
    python eval/run_eval.py --set heldout --label "Held-out"   # eval/heldout.json

Each run is printed and APPENDED to eval/results.md with the date, mode and model.

How a field is scored (same rule as the brief): a checklist field is
Confirmed if any item in it is Confirmed, else Unclear if any item is Unclear,
else Missing. Fields come from the LABELLED project type; if the code detected
another type, labelled fields it never filled count as Missing.

Precision = of the fields the code put in a class, how many the labels agree with.
Recall    = of the fields the labels put in a class, how many the code found.
Overall numbers are micro-averaged (all requests' counts added up first).
Vague-term recall: a labelled vague phrase counts as found if it and a flagged
term overlap as text (one contains the other, case-insensitive).
"""
import json
import os
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / "backend" / ".env")
except ImportError:
    pass

from app.llm import LLMError, SARVAM_MODEL  # noqa: E402
from app.pipeline import review  # noqa: E402

CLASSES = ("confirmed", "unclear", "missing")
LABEL_KEYS = {"confirmed": "confirmed_fields", "unclear": "unclear_fields", "missing": "missing"}


def no_ai(_text):
    raise LLMError("rule-only evaluation")


def field_status(items: list[dict], fields: list[str]) -> dict[str, str]:
    """Status of each labelled field, from the pipeline's items."""
    out = {}
    for f in fields:
        statuses = {it["status"] for it in items if it["field"] == f}
        out[f] = "confirmed" if "confirmed" in statuses else "unclear" if "unclear" in statuses else "missing"
    return out


def class_counts(got: dict[str, str], expected: dict) -> dict[str, dict[str, int]]:
    """Per class: tp (agree), pred (code said this class), gold (labels say this class)."""
    counts = {}
    for c in CLASSES:
        gold = set(expected[LABEL_KEYS[c]])
        pred = {f for f, s in got.items() if s == c}
        counts[c] = {"tp": len(gold & pred), "pred": len(pred), "gold": len(gold)}
    return counts


def vague_found(expected_terms: list[str], flagged_terms: list[str]) -> list[str]:
    flagged = [t.lower() for t in flagged_terms]
    return [v for v in expected_terms if any(v.lower() in t or t in v.lower() for t in flagged)]


def ratio(a: int, b: int) -> str:
    return f"{a / b:.2f}" if b else "n/a"


def frac(a: int, b: int) -> str:
    return f"{a}/{b}" if b else "-"


def model_name(rules_only: bool, providers: set) -> str:
    if rules_only:
        return "none (rule-only mode)"
    names = []
    if "sarvam" in providers:
        names.append(f"Sarvam {SARVAM_MODEL}")
    if "backup" in providers:
        names.append(f"backup {os.getenv('BACKUP_LLM_MODEL', '?')}")
    return ", ".join(names) or "none (AI unavailable, fell back to rules)"


def set_path(argv: list[str]) -> Path:
    """--set NAME reads eval/NAME.json (default: testset). Only plain names, no paths."""
    name = argv[argv.index("--set") + 1] if "--set" in argv else "testset"
    if not name.replace("_", "").replace("-", "").isalnum():
        raise SystemExit(f"--set takes a plain name like 'heldout', got {name!r}")
    path = ROOT / "eval" / f"{name}.json"
    if not path.exists():
        raise SystemExit(f"No such test set: eval/{name}.json")
    return path


def main():
    rules_only = "--rules" in sys.argv
    label = sys.argv[sys.argv.index("--label") + 1] if "--label" in sys.argv else ""
    path = set_path(sys.argv)
    data = json.loads(path.read_text(encoding="utf-8"))

    rows, providers, modes = [], set(), []
    total = {c: {"tp": 0, "pred": 0, "gold": 0} for c in CLASSES}
    vague_hit = vague_all = rejected = type_ok = labelled = 0

    for req in data["requests"]:
        r = review(req["text"], llm=no_ai) if rules_only else review(req["text"])
        modes.append(r["mode"])
        if r["provider"]:
            providers.add(r["provider"])
        rejected += r["stats"]["rejected"]
        exp = req.get("expected")
        if not exp:
            rows.append(f"| {req['id']} | {r['project_type']} | unlabelled | | | | | {r['stats']['rejected']} |")
            continue
        labelled += 1
        fields = exp["confirmed_fields"] + exp["unclear_fields"] + exp["missing"]
        counts = class_counts(field_status(r["items"], fields), exp)
        for c in CLASSES:
            for k in ("tp", "pred", "gold"):
                total[c][k] += counts[c][k]
        flagged = [t for it in r["items"] for t in it["vague_terms"]]
        found = vague_found(exp["vague_terms"], flagged)
        vague_hit += len(found)
        vague_all += len(exp["vague_terms"])
        want_type = exp.get("project_type", r["project_type"])
        type_ok += r["project_type"] == want_type
        type_cell = r["project_type"] if r["project_type"] == want_type else f"**{r['project_type']}** (want {want_type})"
        cells = [f"P {frac(counts[c]['tp'], counts[c]['pred'])}, R {frac(counts[c]['tp'], counts[c]['gold'])}" for c in CLASSES]
        rows.append(f"| {req['id']} | {type_cell} | " + " | ".join(cells)
                    + f" | {frac(len(found), len(exp['vague_terms']))} | {r['stats']['rejected']} |")

    model = model_name(rules_only, providers)
    fell_back = sum(m == "rule_only" for m in modes) if not rules_only else 0
    title = f"## {label + ': ' if label else ''}{date.today().isoformat()}, {'rule-only' if rules_only else 'AI'} mode"
    lines = [
        title, "",
        f"- Model: {model}",
        f"- Test set: `eval/{path.name}`, {len(data['requests'])} team-written requests, {labelled} hand-labelled by the team",
    ]
    if fell_back:
        lines.append(f"- Note: {fell_back} request(s) fell back to rule-only mode during this AI run")
    lines += [
        "",
        "| Request | Project type | Confirmed | Unclear | Missing | Vague terms found | AI suggestions rejected |",
        "|---|---|---|---|---|---|---|",
        *rows, "",
        "| Overall (micro-average) | Precision | Recall |",
        "|---|---|---|",
        *[f"| {c.title()} fields | {ratio(total[c]['tp'], total[c]['pred'])} ({frac(total[c]['tp'], total[c]['pred'])}) "
          f"| {ratio(total[c]['tp'], total[c]['gold'])} ({frac(total[c]['tp'], total[c]['gold'])}) |" for c in CLASSES],
        f"| Vague-term recall | | {ratio(vague_hit, vague_all)} ({frac(vague_hit, vague_all)}) |",
        "",
        f"- Project type correct: {type_ok}/{labelled}",
        f"- AI suggestions rejected by the verifier (quote not in the request): {rejected}",
        "", "",
    ]
    report = "\n".join(lines)
    print(report)

    out = ROOT / "eval" / "results.md"
    if not out.exists():
        out.write_text("# BriefReady evaluation results\n\n"
                       "Written by `eval/run_eval.py`; each run is appended. "
                       "Scoring rules are explained at the top of that script.\n\n", encoding="utf-8")
    with out.open("a", encoding="utf-8") as f:
        f.write(report)
    print(f"Appended to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
