# CyberShield

A cybersecurity risk assessment for small businesses. Answer 30 yes/no-style questions across 6 areas (passwords, network, data, access, updates, staff awareness) and get a risk score, a risk level, and the top 5 things to fix first.

> Educational model only. Not an official security audit or certification.

AI applications capstone project. Work in progress (due Dec 15, 2026).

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

- Python 3.10 or newer (on Mac, use the python.org installer so Tkinter is included)
- `pip install -r requirements.txt` (pandas, seaborn)

Full install and run steps will be added once the app is combined.

## Branches

- `main`: combined, working version
- `layne-logic`: scoring, recommendations, report export, tests
- `partner-ui`: GUI, database, dashboard
