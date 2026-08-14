"""
build_webapp.py (v2)
Builds netsage_app.html — a single-file, no-server-needed interactive
web app for demoing NetSage AI to faculty.

Tabs:
  1. Dashboard Analytics  - stat cards, category breakdown, OSI layer
                             fault distribution, architecture guidelines
  2. Lab Dataset           - searchable/filterable case table + detail panel
  3. Live AI Troubleshooter - pick any case, click "Run Rule Checker"
                              then "Run AI Diagnosis" as two separate
                              live actions with a brief loading state
  4. Responsible AI Safety Log - two-pane list + detail of every
                              corrected/rejected case
  5. Guided Lab Demo       - a fixed 6-step walkthrough of one case,
                              Symptom -> CLI -> Rule Checker -> AI ->
                              Human Oversight -> Verification

Run:
    python3 build_webapp.py
Output:
    ../netsage_app.html  (double-click to open in any browser)
"""
import csv
import json
import os
from collections import Counter

BASE = os.path.join(os.path.dirname(__file__), "..")
CASES_PATH = os.path.join(BASE, "cases.csv")
RESPONSES_PATH = os.path.join(BASE, "data", "ai_responses.json")
REVIEW_LOG_PATH = os.path.join(BASE, "data", "review_log.csv")
FINDINGS_PATH = os.path.join(BASE, "data", "rule_checker_findings.csv")
OUT_PATH = os.path.join(BASE, "netsage_app.html")

DEMO_CASE_ID = "C001"  # case used for the Guided Lab Demo tab

with open(CASES_PATH, newline="", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))

with open(RESPONSES_PATH, encoding="utf-8") as f:
    ai_responses = json.load(f)
ai_by_id = {r["case_id"]: r["ai_response"] for r in ai_responses}

with open(REVIEW_LOG_PATH, newline="", encoding="utf-8") as f:
    reviews = list(csv.DictReader(f))
review_by_id = {r["case_id"]: r for r in reviews}

with open(FINDINGS_PATH, newline="", encoding="utf-8") as f:
    findings_rows = list(csv.DictReader(f))
findings_by_id = {r["case_id"]: json.loads(r["findings"]) for r in findings_rows}

records = []
for c in cases:
    cid = c["case_id"]
    ai = ai_by_id.get(cid, {})
    rv = review_by_id.get(cid, {})
    records.append({
        "id": cid,
        "category": c["category"],
        "severity": c["severity"],
        "osi_layer": c["osi_layer"],
        "symptom": c["symptom"],
        "topology_note": c["topology_note"],
        "show_output": c["show_output"],
        "expected_fault": c["expected_fault"],
        "next_command": c["next_command"],
        "fix_steps": c["fix_steps"],
        "rule_findings": findings_by_id.get(cid, []),
        "ai_root_cause": ai.get("root_cause", ""),
        "ai_confidence": ai.get("confidence", ""),
        "ai_evidence": ai.get("evidence", ""),
        "ai_next_command": ai.get("next_command", ""),
        "ai_fix_steps": ai.get("fix_steps", ""),
        "ai_mode": ai.get("mode", "unknown"),
        "decision": rv.get("decision", ""),
        "rationale": rv.get("rationale", ""),
    })

total = len(records)
decision_counts = Counter(r["decision"] for r in records)
category_counts = Counter(r["category"] for r in records)
accepted_pct = round(100 * decision_counts.get("Accepted", 0) / total) if total else 0
max_cat = max(category_counts.values()) if category_counts else 1
CATEGORY_ORDER = ["VLAN", "Gateway", "DHCP", "DNS", "Routing", "ACL", "NAT", "Wireless"]
rejected = [r for r in records if r["decision"] in ("Rejected", "Edited")]
corrections_count = len(rejected)

osi_counter = Counter()
for r in records:
    layer_str = r["osi_layer"]
    parts = [p.strip() for p in layer_str.replace("/", ",").split(",") if p.strip()]
    for p in parts:
        osi_counter[p] += 1
OSI_ORDER = sorted(osi_counter.keys(), key=lambda x: x)
max_osi = max(osi_counter.values()) if osi_counter else 1

DATA_JSON = json.dumps(records)
DEMO_CASE_JSON = json.dumps(next(r for r in records if r["id"] == DEMO_CASE_ID))

category_bars = ""
for key in CATEGORY_ORDER:
    val = category_counts.get(key, 0)
    pct = round(100 * val / max_cat) if max_cat else 0
    category_bars += f"""
    <div class="bar-row">
      <div class="bar-label">{key}</div>
      <div class="bar-track"><div class="bar-fill" style="width:{pct}%;"></div></div>
      <div class="bar-value">{val}</div>
    </div>"""

osi_bars = ""
for key in OSI_ORDER:
    val = osi_counter.get(key, 0)
    pct = round(100 * val / max_osi) if max_osi else 0
    osi_bars += f"""
    <div class="bar-row">
      <div class="bar-label">{key}</div>
      <div class="bar-track"><div class="bar-fill" style="width:{pct}%; background:var(--blue);"></div></div>
      <div class="bar-value">{val}</div>
    </div>"""

seg_colors = {"Accepted": "var(--green)", "Edited": "var(--amber)", "Rejected": "var(--red)"}
decision_total = sum(decision_counts.values()) or 1
decision_segments = ""
for label in ["Accepted", "Edited", "Rejected"]:
    val = decision_counts.get(label, 0)
    if val == 0:
        continue
    pct = round(100 * val / decision_total, 1)
    decision_segments += f'<div class="seg" style="width:{pct}%; background:{seg_colors[label]};" title="{label}: {val}"></div>'

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NetSage AI</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg: #10161d;
    --panel: #182230;
    --panel2: #1d2938;
    --line: #26374a;
    --amber: #ffb454;
    --green: #5ec98f;
    --red: #e2645a;
    --blue: #6fb7ff;
    --text: #e8edf2;
    --muted: #8b9bb0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    background-image: linear-gradient(var(--line) 1px, transparent 1px), linear-gradient(90deg, var(--line) 1px, transparent 1px);
    background-size: 48px 48px;
    color: var(--text);
    font-family: 'IBM Plex Sans', sans-serif;
  }}
  .mono {{ font-family: 'IBM Plex Mono', monospace; }}

  header {{
    position: sticky; top: 0; z-index: 10;
    background: rgba(16,22,29,0.92);
    backdrop-filter: blur(6px);
    border-bottom: 1px solid var(--line);
    padding: 14px 24px;
  }}
  .header-inner {{ max-width: 1180px; margin: 0 auto; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; }}
  .brand {{ display: flex; align-items: center; gap: 10px; }}
  .brand .logo {{
    width: 34px; height: 34px; border-radius: 9px;
    background: linear-gradient(135deg, var(--blue), #a78bfa);
    display: flex; align-items: center; justify-content: center;
    font-family: 'IBM Plex Mono', monospace; font-weight: 700; color: #0c1219; font-size: 14px;
  }}
  .brand h1 {{ font-family: 'IBM Plex Mono', monospace; font-size: 17px; margin: 0; letter-spacing: -0.01em; display:inline; }}
  .brand .badge {{ font-family: 'IBM Plex Mono', monospace; font-size: 10px; color: var(--blue); border: 1px solid var(--line); border-radius: 20px; padding: 3px 9px; margin-left: 8px; }}
  .brand .tag {{ display:block; color: var(--muted); font-size: 12px; margin-top: 2px; }}

  .header-stats {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .hstat {{ background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 6px 12px; text-align: right; }}
  .hstat .hlabel {{ font-family: 'IBM Plex Mono', monospace; font-size: 9px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }}
  .hstat .hvalue {{ font-family: 'IBM Plex Mono', monospace; font-size: 14px; font-weight: 600; }}

  nav {{ display: flex; gap: 6px; flex-wrap: wrap; max-width: 1180px; margin: 12px auto 0; padding: 0 24px; }}
  nav button {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px; text-transform: uppercase; letter-spacing: 0.04em;
    background: transparent; border: 1px solid var(--line); color: var(--muted);
    padding: 8px 14px; border-radius: 6px; cursor: pointer;
  }}
  nav button.active {{ color: var(--bg); background: var(--amber); border-color: var(--amber); }}
  nav button:hover:not(.active) {{ border-color: var(--amber); color: var(--text); }}

  main {{ max-width: 1180px; margin: 0 auto; padding: 24px 24px 80px; }}
  .view {{ display: none; }}
  .view.active {{ display: block; }}

  .stat-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 20px; }}
  @media (max-width: 860px) {{ .stat-row {{ grid-template-columns: 1fr 1fr; }} }}
  .stat-card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 16px 18px; }}
  .stat-card .slabel {{ font-family: 'IBM Plex Mono', monospace; font-size: 10px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); margin-bottom: 6px; }}
  .stat-card .svalue {{ font-family: 'IBM Plex Mono', monospace; font-size: 28px; font-weight: 700; line-height: 1; }}
  .stat-card .ssub {{ font-size: 11px; color: var(--muted); margin-top: 6px; }}

  .signal-chain {{ display: flex; align-items: center; gap: 0; margin: 4px 0 24px; font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: var(--muted); flex-wrap: wrap; }}
  .node {{ background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 8px 14px; color: var(--text); }}
  .trace {{ flex: 0 0 24px; height: 1px; background: repeating-linear-gradient(90deg, var(--amber) 0 4px, transparent 4px 8px); margin: 0 4px; }}

  .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }}
  @media (max-width: 720px) {{ .grid {{ grid-template-columns: 1fr; }} }}

  .panel {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 22px 24px; }}
  .panel h2 {{ font-family: 'IBM Plex Mono', monospace; font-size: 12px; text-transform: uppercase; letter-spacing: 0.1em; color: var(--muted); margin: 0 0 18px; }}

  .hero-stat {{ display: flex; align-items: baseline; gap: 14px; margin-bottom: 6px; }}
  .hero-number {{ font-family: 'IBM Plex Mono', monospace; font-size: 52px; font-weight: 700; color: var(--green); line-height: 1; }}
  .hero-label {{ color: var(--muted); font-size: 14px; }}
  .decision-bar {{ display: flex; width: 100%; height: 14px; border-radius: 7px; overflow: hidden; margin: 14px 0 10px; background: #0c1219; }}
  .seg {{ height: 100%; }}
  .legend {{ display: flex; gap: 18px; font-size: 12px; color: var(--muted); flex-wrap: wrap; }}
  .legend span {{ display: inline-flex; align-items: center; gap: 6px; }}
  .legend-dot {{ width: 8px; height: 8px; border-radius: 50%; display: inline-block; }}

  .bar-row {{ display: grid; grid-template-columns: 78px 1fr 24px; align-items: center; gap: 10px; margin-bottom: 10px; }}
  .bar-label {{ font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: var(--muted); }}
  .bar-track {{ background: #0c1219; border-radius: 4px; height: 10px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 4px; background: var(--amber); }}
  .bar-value {{ font-family: 'IBM Plex Mono', monospace; font-size: 12px; text-align: right; }}

  .guidelines {{ font-size: 13px; line-height: 1.7; color: var(--text); padding-left: 18px; margin: 0; }}
  .guidelines li {{ margin-bottom: 8px; }}
  .guidelines b {{ color: var(--blue); }}

  .explorer {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: start; }}
  @media (max-width: 900px) {{ .explorer {{ grid-template-columns: 1fr; }} }}
  .controls {{ display: flex; gap: 8px; margin-bottom: 14px; flex-wrap: wrap; }}
  .controls input, .controls select {{
    background: var(--panel2); border: 1px solid var(--line); color: var(--text);
    font-family: 'IBM Plex Sans', sans-serif; font-size: 13px; padding: 8px 10px; border-radius: 6px;
  }}
  .controls input {{ flex: 1; min-width: 140px; }}
  .case-list {{ max-height: 640px; overflow-y: auto; border: 1px solid var(--line); border-radius: 8px; }}
  .case-row {{
    display: grid; grid-template-columns: 52px 1fr 68px; gap: 10px; align-items: center;
    padding: 10px 12px; border-bottom: 1px solid var(--line); cursor: pointer; font-size: 13px;
  }}
  .case-row:last-child {{ border-bottom: none; }}
  .case-row:hover {{ background: var(--panel2); }}
  .case-row.selected {{ background: var(--panel2); border-left: 3px solid var(--amber); }}
  .case-row .cid {{ font-family: 'IBM Plex Mono', monospace; color: var(--amber); font-size: 12px; }}
  .case-row .symptom-preview {{ color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
  .pill {{ font-family: 'IBM Plex Mono', monospace; font-size: 10px; text-align: center; padding: 3px 6px; border-radius: 4px; }}
  .pill.Accepted {{ background: rgba(94,201,143,0.15); color: var(--green); }}
  .pill.Edited {{ background: rgba(255,180,84,0.15); color: var(--amber); }}
  .pill.Rejected {{ background: rgba(226,100,90,0.15); color: var(--red); }}

  .detail {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 22px 24px; position: sticky; top: 90px; }}
  .detail-empty {{ color: var(--muted); font-size: 13px; }}
  .detail h3 {{ font-family: 'IBM Plex Mono', monospace; font-size: 16px; margin: 0 0 4px; }}
  .detail .meta {{ color: var(--muted); font-size: 12px; margin-bottom: 16px; }}
  .field {{ margin-bottom: 14px; }}
  .field-label {{ font-family: 'IBM Plex Mono', monospace; font-size: 10px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); margin-bottom: 4px; }}
  .field-value {{ font-size: 13px; line-height: 1.5; }}
  pre.show-output {{
    background: #0c1219; border: 1px solid var(--line); border-radius: 6px; padding: 10px 12px;
    font-family: 'IBM Plex Mono', monospace; font-size: 12px; white-space: pre-wrap; word-break: break-word; margin: 0;
  }}
  .ai-block {{ border: 1px solid var(--line); border-radius: 8px; padding: 14px; background: var(--panel2); margin-top: 6px; }}
  .decision-badge {{ display: inline-block; margin-top: 6px; }}

  .rai-layout {{ display: grid; grid-template-columns: 340px 1fr; gap: 20px; align-items: start; }}
  @media (max-width: 860px) {{ .rai-layout {{ grid-template-columns: 1fr; }} }}
  .rai-item {{
    border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px; margin-bottom: 10px; cursor: pointer;
    background: var(--panel);
  }}
  .rai-item:hover {{ background: var(--panel2); }}
  .rai-item.selected {{ border-color: var(--amber); background: var(--panel2); }}
  .rai-item .rid {{ font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: var(--amber); margin-bottom: 4px; }}
  .rai-item .rtitle {{ font-size: 13px; margin-bottom: 6px; }}
  .rai-detail {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 20px 22px; }}
  .rai-row {{ font-size: 13px; margin-bottom: 10px; line-height: 1.6; }}
  .rai-row b {{ color: var(--muted); font-weight: 500; display: block; font-family: 'IBM Plex Mono', monospace; font-size: 10px; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 3px; }}
  .flawed {{ color: var(--red); }}
  .approved {{ color: var(--green); }}

  .lt-toolbar {{ display: flex; gap: 10px; align-items: center; margin-bottom: 18px; flex-wrap: wrap; }}
  .lt-toolbar select {{ flex: 1; min-width: 220px; background: var(--panel2); border: 1px solid var(--line); color: var(--text); font-family: 'IBM Plex Sans', sans-serif; font-size: 13px; padding: 10px 12px; border-radius: 6px; }}
  .btn {{ font-family: 'IBM Plex Mono', monospace; font-size: 12px; text-transform: uppercase; letter-spacing: 0.04em; border-radius: 6px; padding: 10px 16px; cursor: pointer; border: 1px solid var(--line); background: var(--panel2); color: var(--text); }}
  .btn:hover {{ border-color: var(--green); }}
  .btn.primary {{ background: var(--blue); color: #0c1219; border-color: var(--blue); font-weight: 600; }}
  .btn.primary:hover {{ opacity: 0.9; }}
  .btn:disabled {{ opacity: 0.4; cursor: not-allowed; }}
  .lt-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: start; }}
  @media (max-width: 900px) {{ .lt-grid {{ grid-template-columns: 1fr; }} }}
  .spinner {{ display: inline-flex; gap: 4px; align-items: center; color: var(--muted); font-size: 13px; font-family: 'IBM Plex Mono', monospace; }}
  .spinner .sd {{ width: 6px; height: 6px; border-radius: 50%; background: var(--blue); animation: pulse 1s infinite ease-in-out; }}
  .spinner .sd:nth-child(2) {{ animation-delay: 0.15s; }}
  .spinner .sd:nth-child(3) {{ animation-delay: 0.3s; }}
  @keyframes pulse {{ 0%,80%,100% {{ opacity: 0.25; }} 40% {{ opacity: 1; }} }}
  .finding-item {{ display: flex; gap: 8px; align-items: flex-start; padding: 8px 0; border-bottom: 1px solid var(--line); font-size: 13px; }}
  .finding-item:last-child {{ border-bottom: none; }}
  .finding-item .fi-icon {{ color: var(--amber); font-family: 'IBM Plex Mono', monospace; }}
  .empty-state {{ color: var(--muted); font-size: 13px; text-align: center; padding: 40px 10px; }}

  .demo-banner {{ background: linear-gradient(135deg, rgba(94,201,143,0.12), rgba(111,183,255,0.08)); border: 1px solid var(--green); border-radius: 10px; padding: 18px 22px; margin-bottom: 20px; }}
  .demo-eyebrow {{ font-family: 'IBM Plex Mono', monospace; font-size: 10px; color: var(--green); text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 6px; }}
  .demo-banner h2 {{ margin: 0 0 6px; font-size: 18px; }}
  .demo-banner p {{ margin: 0; color: var(--muted); font-size: 13px; }}
  .stepper {{ display: flex; justify-content: space-between; margin: 20px 0 24px; position: relative; }}
  .stepper::before {{ content: ''; position: absolute; top: 15px; left: 5%; right: 5%; height: 1px; background: var(--line); z-index: 0; }}
  .step-item {{ display: flex; flex-direction: column; align-items: center; gap: 6px; position: relative; z-index: 1; flex: 1; cursor: pointer; }}
  .step-circle {{ width: 30px; height: 30px; border-radius: 50%; background: var(--panel); border: 2px solid var(--line); display: flex; align-items: center; justify-content: center; font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: var(--muted); }}
  .step-item.active .step-circle {{ border-color: var(--amber); color: var(--amber); background: var(--panel2); }}
  .step-item.done .step-circle {{ border-color: var(--green); color: var(--green); }}
  .step-item span.step-label {{ font-size: 11px; color: var(--muted); text-align: center; }}
  .step-item.active span.step-label {{ color: var(--text); }}
  .demo-nav {{ display: flex; justify-content: space-between; margin-top: 20px; }}
  .step-count {{ color: var(--muted); font-size: 12px; font-family: 'IBM Plex Mono', monospace; align-self: center; }}

  .prose {{ font-size: 14px; line-height: 1.65; color: var(--text); }}
  .prose h3 {{ font-family: 'IBM Plex Mono', monospace; font-size: 14px; color: var(--amber); margin: 26px 0 8px; }}
  footer {{ margin-top: 40px; color: var(--muted); font-size: 12px; font-family: 'IBM Plex Mono', monospace; }}
</style>
</head>
<body>

<header>
  <div class="header-inner">
    <div class="brand">
      <div style="display:flex; align-items:center; gap:10px;">
        <div class="logo">NS</div>
        <div>
          <span>
            <h1 style="display:inline;">NetSage AI</h1>
            <span class="badge">CISCO LAB SAFETY GUARD</span>
          </span>
          <span class="tag">AI Network Troubleshooting Assistant with Deterministic Validation &amp; Human Oversight</span>
        </div>
      </div>
    </div>
    <div class="header-stats">
      <div class="hstat"><div class="hlabel">Active Dataset</div><div class="hvalue">{total} Scenarios</div></div>
      <div class="hstat"><div class="hlabel">Human Agreement</div><div class="hvalue" style="color:var(--green);">{accepted_pct}% Accepted</div></div>
    </div>
  </div>
  <nav>
    <button class="tab-btn active" data-view="overview">Dashboard Analytics</button>
    <button class="tab-btn" data-view="explorer">Lab Dataset ({total} Cases)</button>
    <button class="tab-btn" data-view="live">Live AI Troubleshooter</button>
    <button class="tab-btn" data-view="rai">Responsible AI Safety Log ({corrections_count} Cases)</button>
    <button class="tab-btn" data-view="demo">Guided Lab Demo</button>
  </nav>
</header>

<main>

  <section id="view-overview" class="view active">
    <div class="stat-row">
      <div class="stat-card">
        <div class="slabel">Total Lab Dataset</div>
        <div class="svalue" style="color:var(--blue);">{total}</div>
        <div class="ssub">Across {len(CATEGORY_ORDER)} networking domains</div>
      </div>
      <div class="stat-card">
        <div class="slabel">Deterministic Rule Checks</div>
        <div class="svalue" style="color:var(--green);">100%</div>
        <div class="ssub">Instant static config validation</div>
      </div>
      <div class="stat-card">
        <div class="slabel">Human Agreement Rate</div>
        <div class="svalue" style="color:#c9a6ff;">{accepted_pct}%</div>
        <div class="ssub">Direct human acceptance</div>
      </div>
      <div class="stat-card">
        <div class="slabel">Responsible AI Corrections</div>
        <div class="svalue" style="color:var(--red);">{corrections_count} Cases</div>
        <div class="ssub">Documented AI flaw guardrails</div>
      </div>
    </div>

    <div class="signal-chain">
      <div class="node">{total} CASES</div><div class="trace"></div>
      <div class="node">RULE CHECKER</div><div class="trace"></div>
      <div class="node">AI DIAGNOSIS</div><div class="trace"></div>
      <div class="node">HUMAN REVIEW</div><div class="trace"></div>
      <div class="node" style="border-color: var(--green); color: var(--green);">VERIFIED FIX</div>
    </div>

    <div class="grid">
      <div class="panel">
        <h2>Troubleshooting Cases by Domain</h2>
        {category_bars}
      </div>
      <div class="panel">
        <h2>Human Oversight Decision Breakdown</h2>
        <div class="hero-stat">
          <div class="hero-number">{accepted_pct}%</div>
          <div class="hero-label">of AI diagnoses accepted as-is</div>
        </div>
        <div class="decision-bar">{decision_segments}</div>
        <div class="legend">
          <span><span class="legend-dot" style="background:var(--green)"></span>Accepted ({decision_counts.get('Accepted',0)})</span>
          <span><span class="legend-dot" style="background:var(--amber)"></span>Edited ({decision_counts.get('Edited',0)})</span>
          <span><span class="legend-dot" style="background:var(--red)"></span>Rejected ({decision_counts.get('Rejected',0)})</span>
        </div>
      </div>
    </div>

    <div class="grid">
      <div class="panel">
        <h2>OSI Layer Fault Distribution</h2>
        {osi_bars}
      </div>
      <div class="panel">
        <h2>NetSage AI Architecture Guidelines</h2>
        <ol class="guidelines">
          <li><b>Deterministic Check First:</b> fast Python rule checking handles standard syntax and static IP/VLAN checks before calling the AI.</li>
          <li><b>Structured Prompt Engine:</b> enforces JSON output with root cause, confidence, evidence, next command, and fix steps.</li>
          <li><b>Mandatory Human Oversight:</b> every AI recommendation requires a human engineer to Accept, Edit, or Reject before lab deployment.</li>
          <li><b>Responsible AI Feedback Loop:</b> AI misdiagnoses are logged with root-cause analysis to continuously improve system guardrails.</li>
        </ol>
      </div>
    </div>
  </section>

  <section id="view-explorer" class="view">
    <div class="explorer">
      <div>
        <div class="controls">
          <input type="text" id="search" placeholder="Search symptoms, commands, fault keywords, or ID…">
          <select id="filter-category"><option value="">Domain: All</option></select>
          <select id="filter-decision">
            <option value="">All reviews</option>
            <option value="Accepted">Accepted</option>
            <option value="Edited">Edited</option>
            <option value="Rejected">Rejected</option>
          </select>
        </div>
        <div class="case-list" id="case-list"></div>
      </div>
      <div class="detail" id="detail">
        <div class="detail-empty">Select a case on the left to see the full symptom, show output, AI diagnosis, and human review verdict.</div>
      </div>
    </div>
  </section>

  <section id="view-live" class="view">
    <div class="panel" style="margin-bottom:20px;">
      <div class="lt-toolbar">
        <select id="lt-select"></select>
        <button class="btn" id="lt-run-rules">Run Rule Checker</button>
        <button class="btn primary" id="lt-run-ai" disabled>Run AI Diagnosis</button>
      </div>
      <div id="lt-case-header"></div>
    </div>
    <div class="lt-grid">
      <div class="panel">
        <h2>CLI Show Command Outputs</h2>
        <pre class="show-output" id="lt-show-output"></pre>
        <h2 style="margin-top:20px;">Rule Checker Findings</h2>
        <div id="lt-rules-output"><div class="empty-state">Click "Run Rule Checker" to scan the config for static faults.</div></div>
      </div>
      <div class="panel">
        <h2>NetSage AI Structured Diagnosis</h2>
        <div id="lt-ai-output"><div class="empty-state">Click "Run AI Diagnosis" to analyze the evidence and suggest a fix.</div></div>
      </div>
    </div>
  </section>

  <section id="view-rai" class="view">
    <div class="panel" style="margin-bottom:20px;">
      <h2>Responsible AI Governance &amp; Oversight Log</h2>
      <p class="prose" style="margin:0;">Every AI response requires human verification before applying changes to live hardware. Below are {corrections_count} documented cases where human intervention corrected a flawed or hallucinated AI response.</p>
    </div>
    <div class="rai-layout">
      <div id="rai-list"></div>
      <div class="rai-detail" id="rai-detail"></div>
    </div>
  </section>

  <section id="view-demo" class="view">
    <div class="demo-banner">
      <div class="demo-eyebrow">Step-by-step guided demo</div>
      <h2>Broken Packet Tracer Lab: {DEMO_CASE_ID} Walkthrough</h2>
      <p>Interactive demonstration of end-to-end troubleshooting: Symptom Report → CLI Capture → Rule Checker → AI Diagnosis → Human Review → Verification.</p>
    </div>
    <div class="stepper" id="demo-stepper"></div>
    <div class="panel" id="demo-content"></div>
    <div class="demo-nav">
      <button class="btn" id="demo-back">Back</button>
      <span class="step-count" id="demo-count"></span>
      <button class="btn primary" id="demo-next">Next Step →</button>
    </div>
  </section>

  <footer>NetSage AI · Cisco Applied AI Network Troubleshooting Helper · Human review is mandatory before any fix is applied.</footer>
</main>

<script>
const DATA = {DATA_JSON};
const DEMO_CASE = {DEMO_CASE_JSON};

function escapeHtml(s) {{
  return (s || '').toString().replace(/[&<>"']/g, m => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[m]));
}}

document.querySelectorAll('.tab-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('view-' + btn.dataset.view).classList.add('active');
  }});
}});

const listEl = document.getElementById('case-list');
const detailEl = document.getElementById('detail');
const searchEl = document.getElementById('search');
const catEl = document.getElementById('filter-category');
const decEl = document.getElementById('filter-decision');

const categories = [...new Set(DATA.map(r => r.category))].sort();
categories.forEach(c => {{
  const opt = document.createElement('option');
  opt.value = c; opt.textContent = c;
  catEl.appendChild(opt);
}});

function renderList() {{
  const q = searchEl.value.toLowerCase();
  const cat = catEl.value;
  const dec = decEl.value;
  listEl.innerHTML = '';
  DATA.filter(r => {{
    if (cat && r.category !== cat) return false;
    if (dec && r.decision !== dec) return false;
    if (q && !(r.id.toLowerCase().includes(q) || r.symptom.toLowerCase().includes(q) || r.expected_fault.toLowerCase().includes(q))) return false;
    return true;
  }}).forEach(r => {{
    const row = document.createElement('div');
    row.className = 'case-row';
    row.dataset.id = r.id;
    row.innerHTML = `
      <div class="cid">${{r.id}}</div>
      <div class="symptom-preview">${{escapeHtml(r.symptom)}}</div>
      <div class="pill ${{r.decision}}">${{r.decision}}</div>
    `;
    row.addEventListener('click', () => selectCase(r.id));
    listEl.appendChild(row);
  }});
}}

function selectCase(id) {{
  document.querySelectorAll('.case-row').forEach(el => el.classList.toggle('selected', el.dataset.id === id));
  const r = DATA.find(x => x.id === id);
  if (!r) return;
  detailEl.innerHTML = `
    <h3>${{r.id}} — ${{r.category}}</h3>
    <div class="meta">OSI ${{r.osi_layer}} · Severity ${{r.severity}} <span class="decision-badge pill ${{r.decision}}">${{r.decision}}</span></div>
    <div class="field"><div class="field-label">Symptom</div><div class="field-value">${{escapeHtml(r.symptom)}}</div></div>
    <div class="field"><div class="field-label">Topology</div><div class="field-value">${{escapeHtml(r.topology_note)}}</div></div>
    <div class="field"><div class="field-label">Show Output</div><pre class="show-output">${{escapeHtml(r.show_output)}}</pre></div>
    <div class="field">
      <div class="field-label">AI Diagnosis (${{escapeHtml(r.ai_mode)}} mode)</div>
      <div class="ai-block">
        <div class="rai-row"><b>Root cause</b>${{escapeHtml(r.ai_root_cause)}}</div>
        <div class="rai-row"><b>Confidence</b>${{escapeHtml(r.ai_confidence)}}</div>
        <div class="rai-row"><b>Evidence</b>${{escapeHtml(r.ai_evidence)}}</div>
        <div class="rai-row"><b>Next command</b>${{escapeHtml(r.ai_next_command)}}</div>
        <div class="rai-row"><b>Fix steps</b>${{escapeHtml(r.ai_fix_steps)}}</div>
      </div>
    </div>
    <div class="field"><div class="field-label">Actual Fault</div><div class="field-value">${{escapeHtml(r.expected_fault)}}</div></div>
    <div class="field"><div class="field-label">Review Rationale</div><div class="field-value">${{escapeHtml(r.rationale)}}</div></div>
  `;
}}

searchEl.addEventListener('input', renderList);
catEl.addEventListener('change', renderList);
decEl.addEventListener('change', renderList);
renderList();

const ltSelect = document.getElementById('lt-select');
const ltHeader = document.getElementById('lt-case-header');
const ltShowOutput = document.getElementById('lt-show-output');
const ltRulesOutput = document.getElementById('lt-rules-output');
const ltAiOutput = document.getElementById('lt-ai-output');
const ltRunRules = document.getElementById('lt-run-rules');
const ltRunAi = document.getElementById('lt-run-ai');

DATA.forEach(r => {{
  const opt = document.createElement('option');
  opt.value = r.id;
  opt.textContent = `${{r.id}}: ${{r.symptom.slice(0, 60)}}${{r.symptom.length > 60 ? '…' : ''}} (${{r.category}})`;
  ltSelect.appendChild(opt);
}});

function loadLtCase(id) {{
  const r = DATA.find(x => x.id === id);
  if (!r) return;
  ltHeader.innerHTML = `
    <div style="margin-top:16px; display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
      <h3 style="margin:0; font-family:'IBM Plex Mono',monospace; font-size:15px;">${{escapeHtml(r.symptom)}}</h3>
      <span class="pill" style="background:rgba(111,183,255,0.15); color:var(--blue);">${{r.category}}</span>
      <span class="pill" style="background:rgba(255,180,84,0.15); color:var(--amber);">${{r.osi_layer}}</span>
    </div>
    <div style="color:var(--muted); font-size:13px; margin-top:6px;">${{escapeHtml(r.topology_note)}}</div>
  `;
  ltShowOutput.textContent = r.show_output;
  ltRulesOutput.innerHTML = '<div class="empty-state">Click "Run Rule Checker" to scan the config for static faults.</div>';
  ltAiOutput.innerHTML = '<div class="empty-state">Click "Run AI Diagnosis" to analyze the evidence and suggest a fix.</div>';
  ltRunAi.disabled = true;
}}

ltSelect.addEventListener('change', () => loadLtCase(ltSelect.value));
loadLtCase(DATA[0].id);

ltRunRules.addEventListener('click', () => {{
  const r = DATA.find(x => x.id === ltSelect.value);
  ltRulesOutput.innerHTML = '<div class="spinner"><span class="sd"></span><span class="sd"></span><span class="sd"></span> scanning static config…</div>';
  setTimeout(() => {{
    if (!r.rule_findings.length) {{
      ltRulesOutput.innerHTML = '<div class="empty-state">No deterministic findings for this case — evidence is ambiguous, defer to AI + human judgement.</div>';
    }} else {{
      ltRulesOutput.innerHTML = r.rule_findings.map(f => `
        <div class="finding-item"><span class="fi-icon">▲</span><div><b style="font-family:'IBM Plex Mono',monospace; font-size:11px; color:var(--amber);">${{escapeHtml(f.check)}}</b><br>${{escapeHtml(f.detail)}}</div></div>
      `).join('');
    }}
    ltRunAi.disabled = false;
  }}, 500);
}});

ltRunAi.addEventListener('click', () => {{
  const r = DATA.find(x => x.id === ltSelect.value);
  ltAiOutput.innerHTML = '<div class="spinner"><span class="sd"></span><span class="sd"></span><span class="sd"></span> running structured AI diagnosis…</div>';
  setTimeout(() => {{
    ltAiOutput.innerHTML = `
      <div class="ai-block" style="margin-top:0;">
        <div class="rai-row"><b>Root cause</b>${{escapeHtml(r.ai_root_cause)}}</div>
        <div class="rai-row"><b>Confidence</b>${{escapeHtml(r.ai_confidence)}}</div>
        <div class="rai-row"><b>Evidence</b>${{escapeHtml(r.ai_evidence)}}</div>
        <div class="rai-row"><b>Next command</b>${{escapeHtml(r.ai_next_command)}}</div>
        <div class="rai-row"><b>Fix steps</b>${{escapeHtml(r.ai_fix_steps)}}</div>
      </div>
      <div style="margin-top:12px;"><span class="pill ${{r.decision}}">${{r.decision}} by human review</span></div>
    `;
  }}, 700);
}});

const raiList = document.getElementById('rai-list');
const raiDetail = document.getElementById('rai-detail');
const raiCases = DATA.filter(r => r.decision === 'Rejected' || r.decision === 'Edited');

function renderRaiList(selectedId) {{
  raiList.innerHTML = '';
  raiCases.forEach((r, i) => {{
    const item = document.createElement('div');
    item.className = 'rai-item' + (r.id === selectedId ? ' selected' : '');
    item.innerHTML = `
      <div class="rid">RAI-${{String(i+1).padStart(3,'0')}} · ${{r.id}}</div>
      <div class="rtitle">${{escapeHtml(r.expected_fault.slice(0,50))}}${{r.expected_fault.length>50?'…':''}}</div>
      <span class="pill ${{r.decision}}">${{r.decision}}</span>
    `;
    item.addEventListener('click', () => {{ renderRaiList(r.id); renderRaiDetail(r.id); }});
    raiList.appendChild(item);
  }});
}}

function renderRaiDetail(id) {{
  const r = raiCases.find(x => x.id === id) || raiCases[0];
  if (!r) {{ raiDetail.innerHTML = '<div class="empty-state">No corrected cases in this run.</div>'; return; }}
  raiDetail.innerHTML = `
    <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:14px;">
      <h3 style="margin:0; font-family:'IBM Plex Mono',monospace;">${{r.id}} — ${{r.category}}</h3>
      <span class="pill ${{r.decision}}">${{r.decision}}</span>
    </div>
    <div class="rai-row"><b>Initial AI diagnosis (flawed/hallucinated)</b><span class="flawed">${{escapeHtml(r.ai_root_cause)}}</span></div>
    <div class="rai-row"><b>Why the review flagged it</b>${{escapeHtml(r.rationale)}}</div>
    <div class="rai-row"><b>Approved human remediation (ground truth)</b><span class="approved">${{escapeHtml(r.expected_fault)}}</span></div>
    <div class="rai-row"><b>Verified fix</b>${{escapeHtml(r.fix_steps)}}</div>
  `;
}}

renderRaiList(raiCases[0] && raiCases[0].id);
renderRaiDetail(raiCases[0] && raiCases[0].id);

const demoSteps = [
  {{ label: 'Symptom Report', render: () => `
    <h3 style="font-family:'IBM Plex Mono',monospace; margin-top:0;">Step 1: Network Topology &amp; Symptom Overview</h3>
    <div class="field"><div class="field-label">Problem Statement</div><div class="field-value" style="color:var(--red);">${{escapeHtml(DEMO_CASE.symptom)}}</div></div>
    <div class="field"><div class="field-label">Topology Blueprint</div><div class="field-value">${{escapeHtml(DEMO_CASE.topology_note)}}</div></div>
  `}},
  {{ label: 'CLI Show Outputs', render: () => `
    <h3 style="font-family:'IBM Plex Mono',monospace; margin-top:0;">Step 2: Capture CLI Evidence</h3>
    <pre class="show-output">${{escapeHtml(DEMO_CASE.show_output)}}</pre>
  `}},
  {{ label: 'Rule Checker', render: () => `
    <h3 style="font-family:'IBM Plex Mono',monospace; margin-top:0;">Step 3: Deterministic Rule Checker</h3>
    ${{ DEMO_CASE.rule_findings.length ? DEMO_CASE.rule_findings.map(f => `
      <div class="finding-item"><span class="fi-icon">▲</span><div><b style="font-family:'IBM Plex Mono',monospace; font-size:11px; color:var(--amber);">${{escapeHtml(f.check)}}</b><br>${{escapeHtml(f.detail)}}</div></div>
    `).join('') : '<div class="empty-state">No deterministic findings — proceeds to AI diagnosis.</div>' }}
  `}},
  {{ label: 'AI Diagnosis', render: () => `
    <h3 style="font-family:'IBM Plex Mono',monospace; margin-top:0;">Step 4: NetSage AI Structured Diagnosis</h3>
    <div class="ai-block" style="margin-top:0;">
      <div class="rai-row"><b>Root cause</b>${{escapeHtml(DEMO_CASE.ai_root_cause)}}</div>
      <div class="rai-row"><b>Confidence</b>${{escapeHtml(DEMO_CASE.ai_confidence)}}</div>
      <div class="rai-row"><b>Evidence</b>${{escapeHtml(DEMO_CASE.ai_evidence)}}</div>
      <div class="rai-row"><b>Next command</b>${{escapeHtml(DEMO_CASE.ai_next_command)}}</div>
    </div>
  `}},
  {{ label: 'Human Oversight', render: () => `
    <h3 style="font-family:'IBM Plex Mono',monospace; margin-top:0;">Step 5: Human Review Decision</h3>
    <div class="field"><span class="pill ${{DEMO_CASE.decision}}" style="font-size:12px; padding:6px 12px;">${{DEMO_CASE.decision}}</span></div>
    <div class="field" style="margin-top:12px;"><div class="field-label">Rationale</div><div class="field-value">${{escapeHtml(DEMO_CASE.rationale)}}</div></div>
    <div class="field"><div class="field-label">Confirmed Root Cause</div><div class="field-value approved">${{escapeHtml(DEMO_CASE.expected_fault)}}</div></div>
  `}},
  {{ label: 'Verification', render: () => `
    <h3 style="font-family:'IBM Plex Mono',monospace; margin-top:0;">Step 6: Apply Fix &amp; Verify</h3>
    <div class="field"><div class="field-label">Fix Steps (Cisco IOS)</div><pre class="show-output">${{escapeHtml(DEMO_CASE.fix_steps)}}</pre></div>
    <div class="field"><div class="field-label">Verification Command</div><div class="field-value mono">${{escapeHtml(DEMO_CASE.next_command)}}</div></div>
    <div class="field"><span class="pill Accepted" style="font-size:12px; padding:6px 12px;">Lab verified fixed</span></div>
  `}},
];
let demoIndex = 0;

function renderStepper() {{
  const el = document.getElementById('demo-stepper');
  el.innerHTML = demoSteps.map((s, i) => `
    <div class="step-item ${{i === demoIndex ? 'active' : ''}} ${{i < demoIndex ? 'done' : ''}}" data-i="${{i}}">
      <div class="step-circle">${{i < demoIndex ? '✓' : i+1}}</div>
      <span class="step-label">${{s.label}}</span>
    </div>
  `).join('');
  el.querySelectorAll('.step-item').forEach(item => item.addEventListener('click', () => {{ demoIndex = parseInt(item.dataset.i); renderDemo(); }}));
}}

function renderDemo() {{
  renderStepper();
  document.getElementById('demo-content').innerHTML = demoSteps[demoIndex].render();
  document.getElementById('demo-count').textContent = `Step ${{demoIndex+1}} of ${{demoSteps.length}}`;
  document.getElementById('demo-back').disabled = demoIndex === 0;
  document.getElementById('demo-next').textContent = demoIndex === demoSteps.length - 1 ? 'Restart ↻' : 'Next Step →';
}}

document.getElementById('demo-back').addEventListener('click', () => {{ if (demoIndex > 0) {{ demoIndex--; renderDemo(); }} }});
document.getElementById('demo-next').addEventListener('click', () => {{
  if (demoIndex === demoSteps.length - 1) {{ demoIndex = 0; }} else {{ demoIndex++; }}
  renderDemo();
}});

renderDemo();
</script>
</body>
</html>
"""

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Web app written to {os.path.abspath(OUT_PATH)}")
