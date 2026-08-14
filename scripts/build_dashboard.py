"""
build_dashboard.py
Builds dashboard.html: counts by issue type, severity mix, and the
AI-vs-human agreement rate, styled as a static, self-contained page
(no external JS chart libraries — pure HTML/CSS bars so it opens
anywhere, including inside Packet Tracer lab machines with no internet).
"""
import csv
import json
import os
from collections import Counter, defaultdict

BASE = os.path.join(os.path.dirname(__file__), "..")
CASES_PATH = os.path.join(BASE, "cases.csv")
REVIEW_LOG_PATH = os.path.join(BASE, "data", "review_log.csv")
OUT_PATH = os.path.join(BASE, "dashboard.html")

with open(CASES_PATH, newline="", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))

with open(REVIEW_LOG_PATH, newline="", encoding="utf-8") as f:
    reviews = list(csv.DictReader(f))

total = len(cases)
category_counts = Counter(c["category"] for c in cases)
severity_counts = Counter(c["severity"] for c in cases)
decision_counts = Counter(r["decision"] for r in reviews)
accepted_pct = round(100 * decision_counts.get("Accepted", 0) / total)

category_decisions = defaultdict(lambda: Counter())
for r in reviews:
    category_decisions[r["category"]][r["decision"]] += 1

max_cat = max(category_counts.values())

CATEGORY_ORDER = ["VLAN", "Gateway", "DHCP", "DNS", "Routing", "ACL", "NAT", "Wireless"]

rejected_rows = [r for r in reviews if r["decision"] in ("Rejected", "Edited")]


def bar_rows(counter, order, max_val, color_var="--amber"):
    rows_html = []
    for key in order:
        val = counter.get(key, 0)
        pct = round(100 * val / max_val) if max_val else 0
        rows_html.append(f"""
        <div class="bar-row">
          <div class="bar-label">{key}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{pct}%; background:var({color_var});"></div></div>
          <div class="bar-value">{val}</div>
        </div>""")
    return "\n".join(rows_html)


category_bars = bar_rows(category_counts, CATEGORY_ORDER, max_cat, "--amber")

decision_bar_total = sum(decision_counts.values())
decision_segments = ""
seg_colors = {"Accepted": "var(--green)", "Edited": "var(--amber)", "Rejected": "var(--red)"}
for label in ["Accepted", "Edited", "Rejected"]:
    val = decision_counts.get(label, 0)
    if val == 0:
        continue
    pct = round(100 * val / decision_bar_total, 1)
    decision_segments += f'<div class="seg" style="width:{pct}%; background:{seg_colors[label]};" title="{label}: {val}"></div>'

fault_log_rows = ""
for r in rejected_rows:
    status_class = "status-rejected" if r["decision"] == "Rejected" else "status-edited"
    fault_log_rows += f"""
      <tr>
        <td class="mono">{r['case_id']}</td>
        <td>{r['category']}</td>
        <td class="{status_class}">{r['decision']}</td>
        <td class="mono small">{r['ai_root_cause'][:70]}{'…' if len(r['ai_root_cause'])>70 else ''}</td>
        <td class="mono small">{r['expected_fault'][:70]}{'…' if len(r['expected_fault'])>70 else ''}</td>
      </tr>"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>NetSage AI — Diagnostic Dashboard</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg: #10161d;
    --panel: #182230;
    --panel-line: #26374a;
    --amber: #ffb454;
    --green: #5ec98f;
    --red: #e2645a;
    --text: #e8edf2;
    --muted: #8b9bb0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    background-image:
      linear-gradient(var(--panel-line) 1px, transparent 1px),
      linear-gradient(90deg, var(--panel-line) 1px, transparent 1px);
    background-size: 48px 48px;
    background-position: -1px -1px;
    color: var(--text);
    font-family: 'IBM Plex Sans', sans-serif;
    padding: 40px 24px 80px;
  }}
  .mono {{ font-family: 'IBM Plex Mono', monospace; }}
  .wrap {{ max-width: 980px; margin: 0 auto; }}
  header {{ margin-bottom: 36px; }}
  .eyebrow {{
    font-family: 'IBM Plex Mono', monospace;
    color: var(--amber);
    letter-spacing: 0.14em;
    font-size: 12px;
    text-transform: uppercase;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .eyebrow::before {{
    content: '';
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--green);
    box-shadow: 0 0 8px var(--green);
  }}
  h1 {{
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 700;
    font-size: 32px;
    margin: 10px 0 6px;
    letter-spacing: -0.01em;
  }}
  .sub {{ color: var(--muted); font-size: 15px; max-width: 640px; line-height: 1.5; }}

  .signal-chain {{
    display: flex; align-items: center; gap: 0;
    margin: 28px 0 40px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    color: var(--muted);
    flex-wrap: wrap;
  }}
  .node {{
    background: var(--panel);
    border: 1px solid var(--panel-line);
    border-radius: 6px;
    padding: 8px 14px;
    color: var(--text);
  }}
  .trace {{
    flex: 0 0 28px;
    height: 1px;
    background: repeating-linear-gradient(90deg, var(--amber) 0 4px, transparent 4px 8px);
    margin: 0 4px;
  }}

  .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }}
  @media (max-width: 720px) {{ .grid {{ grid-template-columns: 1fr; }} }}

  .panel {{
    background: var(--panel);
    border: 1px solid var(--panel-line);
    border-radius: 10px;
    padding: 22px 24px;
  }}
  .panel h2 {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--muted);
    margin: 0 0 18px;
  }}

  .hero-stat {{ display: flex; align-items: baseline; gap: 14px; margin-bottom: 6px; }}
  .hero-number {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 56px;
    font-weight: 700;
    color: var(--green);
    line-height: 1;
  }}
  .hero-label {{ color: var(--muted); font-size: 14px; }}

  .decision-bar {{ display: flex; width: 100%; height: 14px; border-radius: 7px; overflow: hidden; margin: 14px 0 10px; background: #0c1219; }}
  .seg {{ height: 100%; }}
  .legend {{ display: flex; gap: 18px; font-size: 12px; color: var(--muted); flex-wrap: wrap; }}
  .legend span {{ display: inline-flex; align-items: center; gap: 6px; }}
  .dot {{ width: 8px; height: 8px; border-radius: 50%; display: inline-block; }}

  .bar-row {{ display: grid; grid-template-columns: 90px 1fr 28px; align-items: center; gap: 10px; margin-bottom: 10px; }}
  .bar-label {{ font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: var(--muted); }}
  .bar-track {{ background: #0c1219; border-radius: 4px; height: 10px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 4px; }}
  .bar-value {{ font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: var(--text); text-align: right; }}

  table {{ width: 100%; border-collapse: collapse; margin-top: 4px; }}
  th {{
    text-align: left; font-family: 'IBM Plex Mono', monospace; font-size: 11px;
    text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted);
    border-bottom: 1px solid var(--panel-line); padding: 8px 10px;
  }}
  td {{ padding: 9px 10px; border-bottom: 1px solid var(--panel-line); font-size: 13px; vertical-align: top; }}
  td.small {{ font-size: 12px; color: var(--muted); }}
  .status-rejected {{ color: var(--red); font-family: 'IBM Plex Mono', monospace; font-size: 12px; }}
  .status-edited {{ color: var(--amber); font-family: 'IBM Plex Mono', monospace; font-size: 12px; }}

  footer {{ margin-top: 36px; color: var(--muted); font-size: 12px; font-family: 'IBM Plex Mono', monospace; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="eyebrow">NetSage AI · Diagnostic Dashboard</div>
    <h1>Applied AI + Network Troubleshooting</h1>
    <p class="sub">Deterministic rule checks and AI diagnosis run against {total} Packet-Tracer-style lab cases, every one reviewed by a human before a fix is accepted.</p>
  </header>

  <div class="signal-chain">
    <div class="node">{total} CASES</div><div class="trace"></div>
    <div class="node">RULE CHECKER</div><div class="trace"></div>
    <div class="node">AI DIAGNOSIS</div><div class="trace"></div>
    <div class="node">HUMAN REVIEW</div><div class="trace"></div>
    <div class="node" style="border-color: var(--green); color: var(--green);">VERIFIED FIX</div>
  </div>

  <div class="grid">
    <div class="panel">
      <h2>AI vs Human Agreement</h2>
      <div class="hero-stat">
        <div class="hero-number">{accepted_pct}%</div>
        <div class="hero-label">of AI diagnoses accepted as-is</div>
      </div>
      <div class="decision-bar">{decision_segments}</div>
      <div class="legend">
        <span><span class="dot" style="background:var(--green)"></span>Accepted ({decision_counts.get('Accepted',0)})</span>
        <span><span class="dot" style="background:var(--amber)"></span>Edited ({decision_counts.get('Edited',0)})</span>
        <span><span class="dot" style="background:var(--red)"></span>Rejected ({decision_counts.get('Rejected',0)})</span>
      </div>
    </div>

    <div class="panel">
      <h2>Cases by Issue Type</h2>
      {category_bars}
    </div>
  </div>

  <div class="panel">
    <h2>Fault Log — Cases the AI Got Wrong (Responsible AI record)</h2>
    <table>
      <thead>
        <tr><th>Case</th><th>Type</th><th>Review</th><th>AI said</th><th>Actual fault</th></tr>
      </thead>
      <tbody>
        {fault_log_rows if fault_log_rows else '<tr><td colspan="5" class="small">No rejected/edited cases in this run.</td></tr>'}
      </tbody>
    </table>
  </div>

  <footer>Generated by build_dashboard.py · Source: cases.csv, review_log.csv · Human review is mandatory before any fix is applied.</footer>
</div>
</body>
</html>
"""

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Dashboard written to {os.path.abspath(OUT_PATH)}")
