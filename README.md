# CyberShield

A cybersecurity risk assessment for small businesses. Answer 30 yes/no-style questions across 6 areas (passwords, network, data, access, updates, staff awareness) and get a risk score, a risk level, and the top 5 things to fix first.

> Educational model only. Not an official security audit or certification.

AI applications capstone project (due Dec 15, 2026).

## Folder layout

```
app.py              Tkinter GUI, starts the app
database.py         SQLite save/load/history
dashboard.py        seaborn chart saved as PNG
scoring.py          validation, scoring, rules, recommendations
report.py           CSV report export
data/questions.csv  the 30 questions
sample_data/        sample answer files for the demo and tests
reports/            exported reports and charts
tests/              unittest tests
```

## Requirements

- Python 3.10 or newer with Tkinter. On Windows and Mac, use the python.org installer so Tkinter is included.
- `pip install -r requirements.txt` (pandas, seaborn). Seaborn pulls in matplotlib behind the scenes; we never import matplotlib ourselves.
- No server, internet or API keys needed. The SQLite database (`cybershield.db`) is created automatically on first run.

## Run it

From this folder:

```
python -m pip install -r requirements.txt
python app.py
```

If `python` isn't recognized on Windows, try `py`. To check Tkinter works, run `python -m tkinter` and close the little test window.

## Demo (about 2 minutes)

1. **New assessment > Import CSV:** pick `sample_data/secure_org.csv`. You get 0/100, Low, no recommendations.
2. Import `sample_data/vulnerable_org_v1.csv` (Riverside Dental, Nov 1). You get 55/100, High, 3 critical findings and the top 5 fixes.
3. Import `sample_data/vulnerable_org_v2.csv` (same org, Dec 1). You get 34/100, Moderate.
4. **History & compare:** search "Riverside Dental", Ctrl-click both rows and compare. Overall drops 21 points: passwords, data and staff awareness improved, and the other three stayed the same.
5. Open one row to see its dashboard again, then **Export report** to save a CSV.
6. Import `sample_data/bad_input.csv`. The app refuses it and lists the 3 problems instead of crashing.

Use made-up organizations only. Don't publish real security answers, your database or your reports.

You can also score a file without the GUI: `python score_file.py sample_data/vulnerable_org_v1.csv`

## Tests

```
python -m unittest -v
```

- `tests/test_scoring.py`: scoring rules, recommendations, report export, bad input (T1-T5, T9).
- `tests/test_database.py`: saving, reopening, history, compare and the chart (T8 plus problem cases).

The GUI itself (T6, T7) is checked by hand. See LAYNE_NOTES.md for expected vs. actual results.

## Submission documents

In `docs/`: the strategic impact memo, test evidence (expected vs. actual), AI use memo, contribution notes, a code explainer and the presentation plan. Start with `docs/SUBMISSION_CHECKLIST.md`. For running the demo on someone else's computer, see `docs/DEMO_DAY.md`.

## Who built what

- Joshua: `app.py` (GUI), `database.py`, `dashboard.py`, repository.
- Layne: `scoring.py`, `report.py`, `score_file.py`, question bank, sample data, tests.
