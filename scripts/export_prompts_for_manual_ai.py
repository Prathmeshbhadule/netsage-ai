"""
export_prompts_for_manual_ai.py
FREE-TIER WORKFLOW (no API key, no paid plan needed).

Writes one .txt file per case into prompts/case_prompts/, already
formatted to paste straight into a claude.ai chat. You copy the
contents, paste into a NEW claude.ai chat, send it, and Claude replies
with the JSON diagnosis. Save that reply into
data/manual_responses/<case_id>.json, then run
compile_manual_responses.py to fold everything back into the pipeline.

Usage:
    python3 export_prompts_for_manual_ai.py
"""
import csv
import os

CASES_PATH = os.path.join(os.path.dirname(__file__), "..", "cases.csv")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts", "case_prompts")

SYSTEM_PROMPT = """You are NetSage, a network-troubleshooting assistant for Cisco Packet
Tracer style labs used by junior engineers. You are a decision-support
tool, not an autonomous fixer: a human reviewer will approve, edit, or
reject every diagnosis you produce before any change is made to a real
or simulated device.

Using ONLY the evidence given (do not invent commands, interfaces, or
output you were not shown), respond with a single JSON object and
NOTHING else - no markdown fences, no preamble, no explanation outside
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


def main():
    with open(CASES_PATH, newline="", encoding="utf-8") as f:
        cases = list(csv.DictReader(f))

    os.makedirs(OUT_DIR, exist_ok=True)
    for case in cases:
        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"---\n\n"
            f"symptom: {case['symptom']}\n"
            f"topology_note: {case['topology_note']}\n"
            f"show_output:\n{case['show_output']}\n\n"
            f"Respond with ONLY the JSON object."
        )
        out_file = os.path.join(OUT_DIR, f"{case['case_id']}.txt")
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(prompt)

    print(f"Wrote {len(cases)} ready-to-paste prompts to {os.path.abspath(OUT_DIR)}")
    print("Next: open claude.ai (free plan is fine), paste each file's contents into")
    print("a chat, and save Claude's JSON reply into data/manual_responses/<case_id>.json")


if __name__ == "__main__":
    main()
