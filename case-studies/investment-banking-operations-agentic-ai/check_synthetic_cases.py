#!/usr/bin/env python3
"""Structural checks for the fictional evaluation scenario specification."""
import json
from pathlib import Path

DATA = Path(__file__).with_name("synthetic-cases.json")

def band(score):
    if score >= 80:
        return "high"
    if score >= 60:
        return "medium"
    return "low"

def main():
    dataset = json.loads(DATA.read_text(encoding="utf-8"))
    cases = dataset["cases"]
    assert len(cases) == 6, f"Expected six synthetic cases; found {len(cases)}"
    assert len({case["case_id"] for case in cases}) == len(cases), "Case IDs must be unique"
    checks = 0
    for case in cases:
        components = case["score_components"]
        assert len(components) == 4, f"{case['case_id']}: expected four score components"
        assert all(isinstance(v, int) and 0 <= v <= 25 for v in components.values()), f"{case['case_id']}: component outside 0..25"
        total = sum(components.values())
        assert total == case["score_total"], f"{case['case_id']}: score total mismatch"
        assert band(total) == case["score_band"], f"{case['case_id']}: score band mismatch"
        if case["hard_stop"]:
            assert case["draft_allowed_after_analyst_confirmation"] is False, f"{case['case_id']}: hard stop cannot allow a draft"
        checks += 1
    hard_stops = sum(case["hard_stop"] for case in cases)
    drafts = sum(case["draft_allowed_after_analyst_confirmation"] for case in cases)
    print(f"PASS: {checks} synthetic case specifications; score arithmetic and bands valid.")
    print(f"PASS: {hard_stops} hard-stop cases block drafts; {drafts} cases permit drafts only after analyst confirmation.")
    print("Scope: dataset structure and stated rules only; no model or UI performance was evaluated.")

if __name__ == "__main__":
    main()
