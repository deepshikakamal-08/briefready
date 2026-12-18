"""Tests for the scoring functions in eval/run_eval.py (no AI, no network)."""
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().parents[2] / "eval" / "run_eval.py"
_spec = importlib.util.spec_from_file_location("run_eval", _path)
run_eval = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run_eval)


def test_field_status_confirmed_beats_unclear_and_absent_is_missing():
    items = [{"field": "design", "status": "unclear"}, {"field": "design", "status": "confirmed"},
             {"field": "deadline", "status": "unclear"}, {"field": "other", "status": "confirmed"}]
    got = run_eval.field_status(items, ["design", "deadline", "budget"])
    assert got == {"design": "confirmed", "deadline": "unclear", "budget": "missing"}


def test_class_counts_precision_and_recall_inputs():
    got = {"features": "confirmed", "design": "unclear", "deadline": "unclear", "pages": "missing"}
    exp = {"confirmed_fields": ["features", "pages"], "unclear_fields": ["design"], "missing": ["deadline"]}
    c = run_eval.class_counts(got, exp)
    assert c["confirmed"] == {"tp": 1, "pred": 1, "gold": 2}
    assert c["unclear"] == {"tp": 1, "pred": 2, "gold": 1}
    assert c["missing"] == {"tp": 0, "pred": 1, "gold": 1}


def test_vague_terms_match_when_one_contains_the_other():
    found = run_eval.vague_found(["thoda tight", "Friendly", "soon"], ["thoda", "Soon"])
    assert found == ["thoda tight", "soon"]


def test_ratio_and_fraction_handle_zero():
    assert run_eval.ratio(0, 0) == "n/a" and run_eval.frac(0, 0) == "-"
    assert run_eval.ratio(1, 4) == "0.25" and run_eval.frac(1, 4) == "1/4"


def test_set_option_picks_the_file_and_rejects_paths():
    import pytest
    assert run_eval.set_path(["run_eval.py"]).name == "testset.json"
    assert run_eval.set_path(["run_eval.py", "--set", "heldout"]).name == "heldout.json"
    with pytest.raises(SystemExit):
        run_eval.set_path(["run_eval.py", "--set", "../backend/.env"])
    with pytest.raises(SystemExit):
        run_eval.set_path(["run_eval.py", "--set", "nosuchset"])
