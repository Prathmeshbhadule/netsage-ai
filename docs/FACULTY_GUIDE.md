# NetSage AI — Explain It To Faculty (Simple Guide)

Use this as your talking script for the demo. Keep it in plain words —
you don't need to explain code, just what each part does and why.

---

## 1. The one-sentence pitch

"We built a helper that reads a networking problem — like 'PC has no
IP address' — and suggests what's wrong and how to fix it, but a
human always checks the AI's answer before anything is applied."

---

## 2. The five things we built (walk through in this order)

**1. The case file — `cases.csv`**
"This is our dataset: 30 real-style Packet Tracer problems — VLAN,
gateway, DHCP, DNS, routing, ACL, NAT, and Wi-Fi issues. Each one has
the symptom the user sees and the actual `show` command output from
the device."

**2. The rule checker — `rule_checker.py`**
"Before we even involve AI, this script checks the configuration data
directly with plain Python logic — things like: is this IP address
duplicated? Is this VLAN wrong? Is this interface shut down? This is
our safety net that doesn't depend on AI at all."
→ *Show:* run `python3 rule_checker.py`, point at
`data/rule_checker_findings.csv`.

**3. The AI diagnosis — `ai_diagnose.py` + `prompts/diagnose_prompt.md`**
"We give the AI a strict format to answer in — it must say what's
wrong, how confident it is, what command to run next, and how to fix
it — always as structured data, never a vague paragraph. It's not
allowed to sound certain unless the evidence actually shows the
fault."
→ *Show:* open one file in `data/ai_responses.json`, and read the
`diagnose_prompt.md` worked example out loud.

**4. Human review — `human_review.py`**
"Every single AI answer is checked against the real, correct answer
for that case. It's marked Accepted, Edited, or Rejected. When the AI
is wrong, we don't hide it — we log it."
→ *Show:* open `docs/responsible_ai_log.md` — this is the
"Responsible AI" record: every case the AI got wrong, what it said,
and what the real answer was.

**5. The dashboard — `dashboard.html`**
"This is the summary view: how many cases of each type, and what
percentage of AI answers we accepted as-is versus rejected."
→ *Show:* open `dashboard.html` in a browser — it's self-contained,
no internet needed.

---

## 3. How we ran the AI without a paid plan

"We don't have an API subscription, so we used the free claude.ai
chat instead of a paid connection. `export_prompts_for_manual_ai.py`
generates a ready-to-paste question for every single case. We pasted
each one into a free claude.ai chat, saved Claude's answer, and
`compile_manual_responses.py` folds all 30 answers back into the same
pipeline — so the review, logging, and dashboard steps run exactly
the same either way. Nothing about the grading changes based on which
mode we used to get the AI's answers."

*(If faculty asks "so is this real AI or fake?" — answer: "Every
answer in this run came from the real Claude model, typed by hand
through the free chat interface, not a paid API. The project also has
a demo-mode fallback that simulates answers so the pipeline can be
tested without touching AI at all — that's clearly labeled in the
data as `"mode": "demo"` versus `"mode": "manual-free-tier"`.)*

---

## 4. Anticipated questions and short answers

**"Why does the AI need a human to check it?"**
"Because a wrong diagnosis on a real network could mean the wrong
fix — like changing an ACL that's actually protecting something. The
AI recommends, the human decides."

**"How do you know the AI isn't just always right or always wrong?"**
"Our review log shows a mix — most cases were accepted, but we
deliberately kept at least 5 where the AI was wrong or needed
correction, and we documented exactly why in the Responsible AI log."

**"What was hard about this project?"**
"Getting the AI to answer in a consistent, checkable format — that's
why we wrote a strict JSON schema and gave it worked examples, so its
answers could be scored automatically instead of us reading 30 free-
text paragraphs by hand."

**"What would you improve with more time?"**
"Feed the rule checker's findings into the AI prompt as extra
evidence, so the two systems reinforce each other instead of running
separately."

---

## 5. Two-minute live demo order

1. Open `netsage_app.html` — this is a real interactive app, not just a
   file. Start on the **Overview** tab — gives the whole picture in
   one screen.
2. Switch to **Case Explorer** — search or filter to one case, click
   it, and walk through the symptom, show output, AI diagnosis, and
   review verdict live, in front of them.
3. Switch to **Responsible AI Log** — show one case the AI got wrong
   and how it was caught.
4. Switch to **How It Works** — one paragraph per pipeline stage, in
   case they want the plain-English version.
5. Close with the Overview tab's agreement percentage as your
   headline number.

*(`dashboard.html` still exists as a lighter, static fallback, but
`netsage_app.html` is the one to lead with — it's interactive and
doesn't require you to jump between separate CSV/JSON/markdown files
during the demo.)*
