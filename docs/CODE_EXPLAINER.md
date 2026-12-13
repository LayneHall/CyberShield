# How the Code Works (so we can both explain it)

Read this together once before the presentation. If someone asks "how does X work?", the answer should be in here.

## The big picture

```
data/questions.csv ─┐
                    ├─> scoring.py ──> result (score, level, findings) ──> app.py shows the dashboard
answers (form/CSV) ─┘        │                                               │
                             └─> recommend() ──> top 5 fixes                 ├─> database.py saves it (SQLite)
                                                                             ├─> dashboard.py saves a chart PNG
                                                                             └─> report.py exports a CSV
```

Three layers:
1. **Logic** (Layne): `scoring.py`, `report.py`, `score_file.py`. No windows, no database. Just "answers in, results out."
2. **App** (Joshua): `app.py` (the window), `database.py` (saving), `dashboard.py` (chart).
3. **Tests**: `tests/test_scoring.py` and `tests/test_database.py`.

Keeping logic separate from the window is why we could test the scoring without clicking anything.

## The files, one at a time

### `data/questions.csv`
30 rows, one per question. Columns: `question_id` (like PW1), `category`, `question`, `weight` (1 to 3, how much it matters), `critical` (Y/N), and `recommendation` (the fix to show if they don't answer Yes). Because the questions are in a file and not in the code, we can change a question without touching Python.

### `scoring.py` (the rules)

**The settings block at the top** holds all 7 rules:
- `ANSWER_POINTS`: Yes = 0, Partially = 1, No = 2, Unsure = 2. More points = more risk.
- `LEVELS`: 75+ Critical, 50+ High, 25+ Moderate, below 25 Low.
- `CRITICAL_FINDING_ANSWERS`: No or Unsure on a critical question is a "critical finding."
- `ESCALATION_MIN_FINDINGS = 2` and `ESCALATE_TO = "High"`: 2 or more findings bumps the level up to at least High.
- `TOP_N = 5`: how many recommendations to show.

Change a number here and the whole app follows.

**The main functions, in the order they run:**
- `load_questions(path)`: reads the questions CSV with pandas and checks it has the right columns, no duplicate IDs and weights from 1 to 3.
- `load_answer_file(path)`: reads an imported answer file. Checks the file exists, has the right columns, and is for one business on one date.
- `clean_answer(raw)`: turns " yes " into "Yes" so small typing differences don't fail.
- `validate_answers(questions, answers)`: returns a list of problems (missing, blank, not a real answer like "Maybe", unknown question ID). Empty list = all good.
- `validate_info(org, assessor, date)`: checks the name isn't blank and the date is YYYY-MM-DD.
- `score_assessment(questions, answers)`: the core. It refuses to run if there are problems. Otherwise:
  1. Points for each answer times the question's weight.
  2. Per category: points earned ÷ worst possible points × 100. That's the category risk %.
  3. Overall = average of the 6 category %s, rounded at the end (0.5 rounds up).
  4. Pick the level from the score.
  5. Find critical findings. If there are 2 or more, raise the level to at least High. It never lowers a level.
  6. Return both `score_level` (what the score alone said) and `level` (after escalation), so the app can say "raised from Low."
- `recommend(questions, answers)`: every question not answered Yes becomes a recommendation. Sort critical first, then by weight, then question order, and keep the top 5.

**Worked example (Riverside Dental, Nov):** Password security has 5 questions with weights 3, 2, 1, 2, 1 = 9, so the worst possible is 9 × 2 = 18 points. They earned 13, and 13 ÷ 18 = 72.2%. Do that for all 6 categories, average them, and you get 55.4, which rounds to 55, High. They also have 3 critical findings (PW1, DP1, EA1), but 55 is already High, so escalation doesn't change anything here. It does for Lakeside Law: score 11 (Low), 2 findings, so it gets raised to High.

### `report.py`
`export_report(...)` writes one CSV with four columns: section, item, value, detail. Rows cover the summary (org, date, score, level), the 6 category scores, the recommendations and the disclaimer. One simple table, so it opens cleanly in Excel. If the file can't be written (say it's open in Excel), you get a message instead of a crash.

### `score_file.py`
Runs the scoring from the terminal: `python score_file.py sample_data/vulnerable_org_v1.csv`. Handy for testing and as a backup demo if the window acts up.

### `app.py` (the window)
A Tkinter app with three pages in a sidebar:
- **New assessment:** fields for organization, your name and date, then the 30 questions grouped by category with Back/Next buttons and a progress bar. `submit()` checks the name and date, checks every question is answered, then calls `score_assessment`, `recommend` and `save_assessment`, and shows the dashboard. **Import CSV** (`import_csv()`) reads a file, cleans and checks the answers, fills in the form and submits it. Any problem shows up in a message box instead of crashing (that's what the `try/except` around each action does).
- **Risk dashboard:** `show_result()` draws the score, level and number of critical findings (red if High or Critical), a pink warning if the level was raised, a bar for each category, the critical issues and the top 5 next steps. It also saves the seaborn chart to `reports/risk_chart.png`.
- **History & compare:** search a business name to list its saved assessments (newest first). Open one to see its dashboard again, or Ctrl-click two and compare them.

### `database.py` (saving)
SQLite, which is a database stored in one file (`cybershield.db`) and built into Python. Three tables:
- `assessments`: one row per assessment (org, assessor, date, overall score, level, number of critical findings).
- `answers`: the 30 answers for each assessment.
- `category_scores`: the 6 category %s for each assessment.

The tables have checks built in (like the score must be 0 to 100 and the answer must be Yes/Partially/No/Unsure), so bad data can't sneak in. `save_assessment` writes all three in one go. If any part fails, none of it is saved. `get_history`, `get_assessment` and `compare` read it back. `compare` refuses if the two assessments are from different businesses.

### `dashboard.py`
Uses seaborn to draw a horizontal bar chart of risk by category and saves it as a PNG. We only import seaborn and pandas here, not matplotlib directly.

## The tests

`python -m unittest -v` runs 26 tests in about 2 seconds. Each test feeds in a sample file and checks the exact numbers we wrote down on Dec 8. They're grouped as normal use, different scenarios and problem cases, which matches what the assignment asks for. See `TEST_EVIDENCE.md`.

## Questions we might get, and short answers

- **Why no AI in the app?** We wanted the same answers to always give the same score, and to be able to explain every number. A small business owner shouldn't have to double-check the tool.
- **Why does "Unsure" count as "No"?** If you don't know you have backups, you can't count on them.
- **Why only 5 recommendations?** Someone with 20 gaps needs to know where to start, not get 20 to-dos.
- **What happens with a bad file?** It lists every problem by question ID and saves nothing. That's the bad_input demo.
- **Where's the data stored?** In `cybershield.db` on your own computer. Nothing goes online.
- **How would you change a rule?** Edit the settings block at the top of `scoring.py`, then run the tests to see which numbers change.
