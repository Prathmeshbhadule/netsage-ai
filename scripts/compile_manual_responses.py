"""
compile_manual_responses.py
FREE-TIER WORKFLOW step 2.

Reads every data/manual_responses/<case_id>.json file you saved from
pasting prompts into claude.ai (free plan), validates it against the
expected schema, and writes data/ai_responses.json in the exact same
format ai_diagnose.py produces -- so human_review.py and
build_dashboard.py run completely unchanged after this.

Each manual_responses/<case_id>.json should contain exactly what
Claude replied with, e.g.:

{
  "root_cause": "...",
  "osi_layer": "...",
  "confidence": "low|medium|high",
  "evidence": "...",
  "next_command": "...",
  "fix_steps": "..."
}

Usage:
    python3 compile_manual_responses.py
"""
import csv
import json
import os

CASES_PATH = os.path.join(os.path.dirname(__file__), "..", "cases.csv")
MANUAL_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "manual_responses")
OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "ai_responses.json")

REQUIRED_KEYS = {"root_cause", "osi_layer", "confidence", "evidence", "next_command", "fix_steps"}


def main():
    with open(CASES_PATH, newline="", encoding="utf-8") as f:
        cases = {row["case_id"]: row for row in csv.DictReader(f)}

    responses = []
    missing = []
    bad = []

    for case_id, case in cases.items():
        path = os.path.join(MANUAL_DIR, f"{case_id}.json")
        if not os.path.exists(path):
            missing.append(case_id)
            continue
        try:
            with open(path, encoding="utf-8") as f:
                ai_json = json.load(f)
        except json.JSONDecodeError as e:
            bad.append((case_id, f"invalid JSON: {e}"))
            continue

        missing_keys = REQUIRED_KEYS - set(ai_json.keys())
        if missing_keys:
            bad.append((case_id, f"missing keys: {missing_keys}"))
            continue

        ai_json["mode"] = "manual-free-tier"
        responses.append({
            "case_id": case_id,
            "category": case["category"],
            "expected_fault": case["expected_fault"],
            "ai_response": ai_json,
        })

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(responses, f, indent=2)

    print(f"Compiled {len(responses)} manual responses -> {os.path.abspath(OUT_PATH)}")
    if missing:
        print(f"\n{len(missing)} case(s) still missing a saved response:")
        print(", ".join(missing))
        print("Paste those into claude.ai and save the reply, then re-run this script.")
    if bad:
        print(f"\n{len(bad)} response file(s) had a problem:")
        for cid, reason in bad:
            print(f"  {cid}: {reason}")


if __name__ == "__main__":
    main()
