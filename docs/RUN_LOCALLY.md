# Run NetSage AI Locally

You only need Python installed — nothing else. No Anthropic account
required for the default (demo) mode.

## 1. Install Python (skip if you already have it)

- **Windows:** go to python.org/downloads, download the latest
  Python 3, and during install **check the box "Add Python to PATH."**
- **Mac:** open Terminal and run `python3 --version`. If it's missing,
  install from python.org/downloads or run `brew install python3`
  if you have Homebrew.
- **Linux:** `python3 --version` — almost always already installed.

Check it worked:
```bash
python3 --version
```
You should see something like `Python 3.11.x`.

## 2. Unzip the project

Extract `netsage-ai.zip` anywhere convenient (Desktop is fine). You
should end up with a `netsage-ai` folder containing `README.md`,
`cases.csv`, `scripts/`, `prompts/`, `data/`, `docs/`.

## 3. Open a terminal in that folder

- **Windows:** open the `netsage-ai` folder in File Explorer, click
  the address bar, type `cmd`, press Enter.
- **Mac:** right-click the `netsage-ai` folder → Services → New
  Terminal at Folder (or open Terminal and `cd` to it).
- **Linux:** right-click inside the folder → "Open Terminal Here" (or
  `cd` to it manually).

Then move into the scripts folder:
```bash
cd scripts
```

## 4. Run the pipeline, one script at a time

```bash
python3 generate_cases.py     # rebuilds cases.csv from scratch (optional — it's already included)
python3 rule_checker.py       # deterministic config checks
python3 ai_diagnose.py        # AI diagnosis — runs in DEMO MODE automatically (no key needed)
python3 human_review.py       # scores AI vs the correct answer, writes the Responsible AI log
python3 build_dashboard.py    # builds dashboard.html (static summary)
python3 build_webapp.py       # builds netsage_app.html (the interactive app — open this one)
```

On Windows, if `python3` isn't recognized, use `python` instead of
`python3` for every command above.

Each script prints what it did and where it saved the output — you'll
see files appear in `data/`, `docs/`, and the project root as you go.

## 5. View the results

- Open `netsage-ai/netsage_app.html` by double-clicking it — this is the
  full interactive app: an Overview tab, a searchable/filterable Case
  Explorer (click any case to see its symptom, show output, AI
  diagnosis, and review verdict), a Responsible AI Log tab, and a How
  It Works tab. **This is the one to show faculty.** No internet
  connection required, no server needed.
- `netsage-ai/dashboard.html` is a simpler, static summary-only view if
  you just want the top-line numbers.
- Open `netsage-ai/docs/responsible_ai_log.md` in any text editor (or
  Notepad) to see the AI's mistakes and corrections in plain markdown.
- Open `netsage-ai/data/review_log.csv` in Excel/Sheets to see every
  case's verdict (Accepted / Edited / Rejected).

## 6. (Optional) Use the real, free claude.ai chat instead of demo mode

If you want genuine AI answers instead of the built-in simulator:
```bash
python3 export_prompts_for_manual_ai.py
```
This creates one `.txt` file per case in `prompts/case_prompts/`.
For each file: open a new chat on **claude.ai** (free plan works),
paste the file's contents in, send it, and save Claude's JSON reply
into `data/manual_responses/CXXX.json` (matching the case ID). Once
you've saved a batch of replies:
```bash
python3 compile_manual_responses.py
python3 human_review.py
python3 build_dashboard.py
```
`compile_manual_responses.py` will tell you exactly which case IDs
still need a saved reply, so you can do this a few at a time.

## Troubleshooting

| Problem | Fix |
|---|---|
| `python3: command not found` | Use `python` instead, or reinstall Python and check "Add to PATH." |
| `ModuleNotFoundError` | This project uses only Python's built-in libraries — you shouldn't need to install anything. If you do see this, run `pip install --upgrade pip` and try again. |
| `FileNotFoundError` for cases.csv | Make sure you're running scripts from inside the `scripts/` folder, not the project root. |
| Dashboard looks unstyled/plain | You need an internet connection the first time you open `dashboard.html`, since it loads a font from Google Fonts. It'll still work fine offline, just with a default system font. |
