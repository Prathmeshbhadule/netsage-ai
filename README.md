# NetSage AI — Applied AI + Network Troubleshooting
Virtual Internship Program 2026 · Project 2

## 🌐 Live Demo
https://netsageai-app.web.app

---

An AI-assisted troubleshooter for Cisco Packet Tracer lab problems. It
reads symptoms and `show`-command output, suggests a likely root
cause, OSI layer, next command, and fix — and **always requires a
human to review and approve before a fix is accepted.**

## What's in this project

| File | Deliverable it satisfies |
|---|---|
| `cases.csv` | Case dataset — 30 troubleshooting cases across VLAN, Gateway, DHCP, DNS, Routing, ACL, NAT, Wireless |
| `prompts/diagnose_prompt.md` | AI prompt library — structured JSON schema + 3 worked examples |
| `scripts/rule_checker.py` | Deterministic (non-AI) rule-based validation script |
| `scripts/ai_diagnose.py` | Runs every case through the AI assistant, saves responses |
| `scripts/human_review.py` | Human review pass — Accepted / Edited / Rejected + rationale |
| `scripts/build_dashboard.py` | Builds `dashboard.html` — issue-type counts, AI vs human agreement |
| `docs/responsible_ai_log.md` | Log of every case where AI was corrected by a human |
| `data/rule_checker_findings.csv` | Output of the deterministic checker |
| `data/ai_responses.json` | Raw AI JSON responses per case |
| `data/review_log.csv` | Full review log for all 30 cases |
| `netsage_app.html` | **The interactive web app** — Dashboard Analytics, Case Explorer, Live AI Troubleshooter, Responsible AI Safety Log, and a Guided Lab Demo, all in one clickable page. This is what to show faculty. |
| `dashboard.html` | Static summary-only dashboard (kept for a quick at-a-glance view) |
| `docs/DEPLOY_FIREBASE.md` | Get a real shareable URL (e.g. `your-project.web.app`) via Firebase Hosting's free tier |
| `scripts/export_prompts_for_manual_ai.py` | Free-tier workflow step 1 — generates paste-ready prompts |
| `scripts/compile_manual_responses.py` | Free-tier workflow step 2 — folds saved replies back into the pipeline |
| `docs/FACULTY_GUIDE.md` | Plain-language script for explaining/demoing this project |
| `docs/RUN_LOCALLY.md` | Step-by-step setup for running this on your own computer |
| `docs/COURSE_ALIGNMENT.md` | Maps each part of this project to what you learned in the three prerequisite courses |

### What's in `netsage_app.html`

- **Dashboard Analytics** — stat cards (dataset size, rule-check
  coverage, human agreement rate, correction count), category and OSI
  layer breakdowns, and the architecture principles behind the design.
- **Lab Dataset** — a searchable/filterable table of all cases; click
  any row for the full symptom, show output, AI diagnosis, and review
  verdict in a detail panel.
- **Live AI Troubleshooter** — pick any case from a dropdown, click
  "Run Rule Checker" to see the deterministic findings, then "Run AI
  Diagnosis" to see the structured AI output — a live, click-through
  demo of the actual pipeline.
- **Responsible AI Safety Log** — a two-pane browser of every
  corrected/rejected case: what the AI got wrong, why it was flagged,
  and the approved human remediation.
- **Guided Lab Demo** — a fixed 6-step walkthrough (Symptom → CLI →
  Rule Checker → AI Diagnosis → Human Oversight → Verification) of one
  case, with Back/Next buttons — good for narrating the pipeline live.

## How to run it end to end

```bash
cd scripts
python3 generate_cases.py     # (re)builds cases.csv from scratch
python3 rule_checker.py       # deterministic config checks -> data/rule_checker_findings.csv
python3 ai_diagnose.py        # AI diagnosis per case -> data/ai_responses.json
python3 human_review.py       # scores AI vs ground truth -> data/review_log.csv, docs/responsible_ai_log.md
python3 build_dashboard.py    # -> ../dashboard.html (static summary)
python3 build_webapp.py       # -> ../netsage_app.html (interactive app — open this one for demos)
```

### Three ways to get the AI diagnosis — pick whichever you have

**No Anthropic plan? Use the free claude.ai workflow (recommended):**
```bash
cd scripts
python3 export_prompts_for_manual_ai.py
# -> writes one ready-to-paste .txt file per case into prompts/case_prompts/
```
For each `prompts/case_prompts/CXXX.txt`: open a **new chat on
claude.ai (free plan works fine)**, paste the file's contents, send
it, and save Claude's JSON reply into `data/manual_responses/CXXX.json`
(just the JSON, nothing else). Once you've done all 30 (or however
many you need for the demo):
```bash
python3 compile_manual_responses.py
# -> folds every saved reply into data/ai_responses.json,
#    in the exact same format the other scripts expect
python3 human_review.py
python3 build_dashboard.py
```
`compile_manual_responses.py` tells you exactly which case IDs are
still missing a saved response, so you can do this in batches.

**Have a paid API key?** `ai_diagnose.py` calls the real Claude API
when `ANTHROPIC_API_KEY` is set (`pip install anthropic
--break-system-packages` first) — fully automatic, no copy-pasting.

**Just want to test the pipeline with no AI at all?** Run
`ai_diagnose.py` with no key set and it runs in **DEMO MODE**: a
small, deterministic simulator that mimics the JSON schema (right
about 82% of the time, on purpose) so review/logging/dashboard can be
exercised end-to-end.

Every response is tagged in `ai_responses.json` so you always know
where it came from: `"mode": "live"` (paid API), `"mode":
"manual-free-tier"` (pasted into free claude.ai), or `"mode": "demo"`
(simulator). Nothing downstream changes based on the mode.

## Design choices worth knowing about

- **Two independent checks, not one.** `rule_checker.py` never reads
  the AI's answer — it inspects the structured config fields in
  `cases.csv` directly (duplicate IPs, VLAN mismatches, interface
  state, missing routes...). That's the point: a human/AI mistake in
  diagnosis shouldn't also blind the safety net.
- **The AI is not allowed to sound more confident than its evidence.**
  The prompt schema forces a `confidence` field and instructs the
  model to say "low" and ask for more evidence rather than guess.
  `human_review.py` treats low-confidence hits as "Edited," not
  "Accepted."
- **Every rejected/edited case is logged with the actual fault next to
  the AI's guess** in `docs/responsible_ai_log.md` — this is the
  auditable record for the "Responsible AI" requirement, not just a
  pass/fail count.

## Demo video outline (5–10 min, matches the "How Your Work Will Be
Checked" checklist)
1. Show one broken case in Packet Tracer (symptom + show output).
2. Run `rule_checker.py` on it, show the deterministic finding.
3. Run `ai_diagnose.py` on it, show the JSON diagnosis.
4. Show the human-review decision and, for a Rejected case, the
   correction in `responsible_ai_log.md`.
5. Open `dashboard.html` and show the issue-type breakdown and AI vs
   human agreement rate.
6. Apply the real fix in Packet Tracer and verify it with the
   suggested `next_command`.
