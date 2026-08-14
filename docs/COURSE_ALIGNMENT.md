# Course Alignment — How NetSage AI Applies What You Learned

This project is the applied capstone for three Cisco Networking
Academy courses. Below is exactly which project component demonstrates
each course's learning outcomes — useful for your submission write-up
and for answering faculty questions about *why* the project is built
this way.

---

## 1. Introduction to Modern AI
This course covers what AI/LLMs are, what they can and can't do, and
how to write effective prompts.

| What you learned | Where it shows up in NetSage AI |
|---|---|
| How a chatbot/LLM actually generates answers, and its limits | `prompts/diagnose_prompt.md` explicitly instructs the model to only use the evidence it's given and to say "low confidence" instead of guessing — a direct application of understanding what AI can/can't reliably do |
| Prompt-writing technique (clear instructions, examples, format) | The prompt uses a strict JSON schema **plus 3 worked examples (few-shot prompting)** so the model's answers are consistent and machine-checkable |
| Practicing with real chatbot tools (incl. Claude) | `scripts/export_prompts_for_manual_ai.py` + `compile_manual_responses.py` is literally you running structured prompts through claude.ai by hand and capturing the results |

---

## 2. Apply AI: Analyze Customer Reviews
This course teaches how to pull structured themes/sentiment out of
unstructured text using an LLM plus a spreadsheet, and how to judge
whether the AI's output is trustworthy.

| What you learned | Where it shows up in NetSage AI |
|---|---|
| Turning unstructured text (reviews) into structured categories (theme, sentiment) using an LLM | Same technique, different domain: turning unstructured network symptoms/show-output into structured categories (`root_cause`, `osi_layer`, `confidence`) |
| Extracting structured fields from an LLM response for spreadsheet analysis | `ai_diagnose.py` / `compile_manual_responses.py` parse the AI's JSON into rows that feed straight into `data/ai_responses.json` and `data/review_log.csv`, just like pulling sentiment labels into a spreadsheet |
| Checking AI output against ground truth instead of trusting it blindly | `human_review.py` compares every AI answer to the actual fault and labels it Accepted / Edited / Rejected — the same "AI-generated, human-verified" workflow taught for review analysis |
| Communicating AI-derived insights back to stakeholders | `dashboard.html` turns the reviewed results into a simple, readable summary — the same idea as summarizing review sentiment trends for a business stakeholder |

---

## 3. Data Analytics Essentials
This course covers the data analytics lifecycle: gathering data,
cleaning/structuring it, analyzing it, and visualizing/communicating
results — plus a dedicated module on ethics and bias in data.

| What you learned | Where it shows up in NetSage AI |
|---|---|
| Data gathering & investigation (Module 2) | `cases.csv` was built as a structured dataset from realistic troubleshooting scenarios, with consistent fields for every record |
| Preparing and cleaning data for analysis (Modules 3–4) | Every case has both a human-readable side (symptom, show output) and a **clean structured side** (IP, mask, VLAN, interface status...) specifically so it can be analyzed programmatically, not just read |
| Analyzing data with rules/statistics (Module 5) | `rule_checker.py` is a deterministic, rule-based analysis pass over the structured fields — the same "apply logic to structured data to find patterns/errors" skill, done in Python instead of Excel formulas |
| Dashboards & data storytelling (Module 8, Tableau-equivalent) | `dashboard.html` — issue-type breakdown, AI-vs-human agreement rate, presented as a single-screen summary, the same goal as a Tableau dashboard |
| Ethics and bias in data (Module 9) | `docs/responsible_ai_log.md` is a direct application of this: it documents every case where the AI's output was wrong or unreliable, rather than hiding errors — treating the AI's output like any other data source that needs bias/error checking before being trusted |

---

## One-line summary for your submission

> "NetSage AI applies prompt engineering and AI-limitation awareness
> from *Introduction to Modern AI*, structured extraction and
> human-verification of AI output from *Apply AI: Analyze Customer
> Reviews*, and the full data lifecycle — collection, cleaning,
> rule-based analysis, dashboarding, and bias/ethics review — from
> *Data Analytics Essentials*, applied to a Cisco networking
> troubleshooting use case."
