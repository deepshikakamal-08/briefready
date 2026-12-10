"""Evaluate BriefReady on eval/testset.json.

Usage (from the repo root, with SARVAM_API_KEY set):
    python eval/run_eval.py            # real AI
    python eval/run_eval.py --rules    # rule-only mode, no API calls

Reports, per request: confirmed / unclear / missing counts, and how many AI
suggestions the verifier rejected (quotes not in the request = would-be
invented facts). For rows with hand labels in "expected", it also reports
missing-field recall and precision and vague-term recall.

Expected label format:
  "expected": {"missing": ["pages", "budget"], "vague_terms": ["modern", "soon"]}
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / "backend" / ".env")
except ImportError:
    pass

from app.llm import LLMError  # noqa: E402
from app.pipeline import review  # noqa: E402


def no_ai(_text):
    raise LLMError("rule-only evaluation")


def main():
    rules_only = "--rules" in sys.argv
    data = json.loads((ROOT / "eval" / "testset.json").read_text(encoding="utf-8"))
    rows, totals = [], {"rejected": 0, "items": 0}
    recall, precision, vrecall = [], [], []
    for req in data["requests"]:
        r = review(req["text"], llm=no_ai) if rules_only else review(req["text"])
        s = r["stats"]
        totals["rejected"] += s["rejected"]
        totals["items"] += s["confirmed"] + s["unclear"]
        line = f'{req["id"]:<4} {r["mode"]:<9} {r["project_type"]:<10} C={s["confirmed"]:<2} U={s["unclear"]:<2} M={s["missing"]:<2} rejected={s["rejected"]}'
        exp = req.get("expected")
        if exp:
            got_missing = {m["field"] for m in r["missing"]}
            want_missing = set(exp.get("missing", []))
            if want_missing:
                rec = len(got_missing & want_missing) / len(want_missing)
                recall.append(rec)
                line += f"  missing-recall={rec:.2f}"
            if got_missing:
                prec = len(got_missing & want_missing) / len(got_missing) if want_missing else 0.0
                precision.append(prec)
                line += f"  missing-precision={prec:.2f}"
            want_v = {v.lower() for v in exp.get("vague_terms", [])}
            got_v = {t.lower() for it in r["items"] for t in it["vague_terms"]}
            if want_v:
                vr = len(got_v & want_v) / len(want_v)
                vrecall.append(vr)
                line += f"  vague-recall={vr:.2f}"
        rows.append(line)
    print("\n".join(rows))
    print("-" * 70)
    print(f"Requests: {len(data['requests'])}")
    print(f"Items shown (confirmed+unclear): {totals['items']}")
    print(f"AI suggestions rejected by the verifier (quote not in request): {totals['rejected']}")
    print("Invented facts reaching the brief: 0 by construction (every shown item has a verified quote)")
    avg = lambda xs: f"{sum(xs) / len(xs):.2f} over {len(xs)} labelled" if xs else "n/a (no labels yet)"
    print(f"Missing-field recall: {avg(recall)}")
    print(f"Missing-field precision: {avg(precision)}")
    print(f"Vague-term recall: {avg(vrecall)}")


if __name__ == "__main__":
    main()
