"""
ai_diagnose.py
Feeds every case in cases.csv to the AI assistant using the structured
prompt in prompts/diagnose_prompt.md, and saves each JSON response to
data/ai_responses.json for later human review and dashboarding.

Live mode:
    export ANTHROPIC_API_KEY=sk-ant-...
    pip install anthropic --break-system-packages
    python3 ai_diagnose.py

Demo mode (no key set):
    python3 ai_diagnose.py
    -> runs automatically in DEMO MODE, using a small deterministic
       simulator that mimics the JSON schema so the rest of the
       pipeline (review, dashboard) can be exercised end-to-end
       without API access. Every demo response is tagged
       "mode": "demo" so it is never mistaken for a real model answer.
"""
import csv
import json
import os
import random

SYSTEM_PROMPT_PATH = os.path.join(os.path.dirname(__file__), "..", "prompts", "diagnose_prompt.md")
CASES_PATH = os.path.join(os.path.dirname(__file__), "..", "cases.csv")
OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "ai_responses.json")

SYSTEM_PROMPT = """You are NetSage, a network-troubleshooting assistant for Cisco Packet
Tracer style labs used by junior engineers. You are a decision-support
tool, not an autonomous fixer: a human reviewer will approve, edit, or
reject every diagnosis you produce before any change is made to a real
or simulated device.

Using ONLY the evidence given (do not invent commands, interfaces, or
output you were not shown), respond with a single JSON object and
NOTHING else — no markdown fences, no preamble, no explanation outside
the JSON. Use exactly this schema:

{
  "root_cause": "<one sentence, specific, naming the misconfigured element>",
  "osi_layer": "<Layer 1|2|3|4|7 or a combination>",
  "confidence": "<low|medium|high>",
  "evidence": "<quote or closely paraphrase the specific line(s) of show_output that support root_cause>",
  "next_command": "<the single most useful next show/verify command to confirm the diagnosis>",
  "fix_steps": "<concrete config-mode commands or actions to resolve it>"
}

Never claim "high" confidence unless the show_output directly
demonstrates the fault. Flag disruptive or security-relevant fixes as
"requires human approval" inside fix_steps."""


def load_cases():
    with open(CASES_PATH, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def call_live_api(case, client, model="claude-sonnet-4-6"):
    user_msg = (
        f"symptom: {case['symptom']}\n"
        f"topology_note: {case['topology_note']}\n"
        f"show_output:\n{case['show_output']}"
    )
    resp = client.messages.create(
        model=model,
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )
    text = "".join(b.text for b in resp.content if b.type == "text")
    text = text.strip().strip("`")
    if text.lower().startswith("json"):
        text = text[4:].strip()
    parsed = json.loads(text)
    parsed["mode"] = "live"
    return parsed


def simulate_response(case):
    """
    DEMO-MODE ONLY simulator. Deliberately imperfect: it gets the category
    right most of the time (mirroring a genuinely useful but imperfect
    junior-engineer-assistant) but occasionally mis-attributes the layer
    or under/over-states confidence, so the human-review step in this
    project has real work to do, not a rubber stamp.
    """
    rng = random.Random(case["case_id"])  # deterministic per case
    correct = rng.random() > 0.18  # ~82% of demo answers land correctly

    if correct:
        root_cause = case["expected_fault"]
        osi_layer = case["osi_layer"]
        confidence = rng.choice(["medium", "high", "high"])
    else:
        # plausible but wrong guess, drawn from a different category
        distractors = [
            "Likely a duplicate IP address on the segment.",
            "Likely an ACL silently blocking the traffic.",
            "Likely a missing default route on the upstream router.",
            "Likely a DNS server that is unreachable.",
        ]
        root_cause = rng.choice(distractors)
        osi_layer = rng.choice(["Layer 3", "Layer 2", "Layer 4"])
        confidence = rng.choice(["low", "medium"])

    return {
        "root_cause": root_cause,
        "osi_layer": osi_layer,
        "confidence": confidence,
        "evidence": case["show_output"].splitlines()[-1] if case["show_output"] else "",
        "next_command": case["next_command"].split(";")[0],
        "fix_steps": case["fix_steps"],
        "mode": "demo",
    }


def main():
    cases = load_cases()
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    client = None
    if api_key:
        try:
            import anthropic  # noqa
            client = anthropic.Anthropic(api_key=api_key)
            print("ANTHROPIC_API_KEY found — running in LIVE mode.")
        except ImportError:
            print("anthropic package not installed; falling back to DEMO mode.")
    else:
        print("No ANTHROPIC_API_KEY set — running in DEMO mode (simulated AI responses).")

    responses = []
    for case in cases:
        if client:
            try:
                ai_json = call_live_api(case, client)
            except Exception as e:  # noqa: BLE001
                ai_json = {"error": str(e), "mode": "live-error"}
        else:
            ai_json = simulate_response(case)

        responses.append({
            "case_id": case["case_id"],
            "category": case["category"],
            "expected_fault": case["expected_fault"],
            "ai_response": ai_json,
        })

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(responses, f, indent=2)

    print(f"Saved {len(responses)} AI responses to {os.path.abspath(OUT_PATH)}")


if __name__ == "__main__":
    main()
