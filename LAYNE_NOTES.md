# Layne's half: scoring, recommendations, report, tests

Status Dec 8: all built, all 21 automated tests pass, every expected number in PLAN.md section 5 matches.
Only standard library + pandas used. No new libraries to flag.

## What's in this folder

```
scoring.py            load questions, check answers, score, rules, recommendations
report.py             export one assessment to a CSV
score_file.py         run the scoring on a file from the terminal (no GUI needed)
data/questions.csv    the 30 questions
sample_data/          the 5 sample answer files
tests/test_scoring.py 21 automated tests (unittest)
tests/__init__.py     empty file; needed so "python -m unittest" finds the tests
reports/              exported reports land here
```

This folder is laid out like the repo, so these files can be copied straight onto the `layne-logic` branch.

## How to run it

From inside this folder:

```
python -m unittest -v                                       # run all tests
python score_file.py sample_data/vulnerable_org_v1.csv      # score one file
python score_file.py sample_data/vulnerable_org_v1.csv --export   # and save a report
```

## How the code works (so we can both explain it)

**1. Loading.** `load_questions` reads `questions.csv` with pandas and checks it has the right columns, no repeated IDs, and weights of 1-3. `load_answer_file` reads an answer file (the Import button). It checks the file exists, has the right columns, and is for one organization on one date. Neither one crashes on a bad file: they give back a plain message instead.

**2. Checking answers.** `validate_answers` goes through all 30 questions and returns a list of problems: missing, blank, not one of Yes/Partially/No/Unsure, or a question ID we don't know. An empty list means it's OK. Answers are cleaned first, so " yes " counts as "Yes". `validate_info` checks the organization, assessor and date. If anything is wrong, `score_assessment` refuses to score, so nothing bad can be saved.

**3. Scoring (rules 1-4).** Each answer gets points (Yes 0, Partially 1, No 2, Unsure 2), times the question's weight. For each category: points earned divided by the worst possible, times 100. The overall score is the average of the 6 categories. Then the score maps to a level: 0-24 Low, 25-49 Moderate, 50-74 High, 75+ Critical.

**4. Critical findings and escalation (rules 5-6).** A critical finding is a question marked critical that was answered No or Unsure. "Partially" doesn't count. If there are 2 or more, the level goes up to at least High. It never goes *down*: an org already at Critical stays Critical. The result has both `score_level` (what the score alone said) and `level` (after the rule), so the app can say "raised from Low".

**5. Recommendations (rule 7).** Every question not answered Yes gives a recommendation. Sort by critical first, then by weight, then by question order, and keep the top 5.

**6. Report.** `export_report` writes one CSV with four columns (section, item, value, detail): a summary, the 6 category scores, the recommendations, and the disclaimer. It opens cleanly in Excel. If the file can't be written (for example it's open in Excel), you get a clear message instead of a crash.

**All the rules are in one block at the top of `scoring.py`.** If we change a rule (like dropping "Unsure counts as No"), we only change that block. The tests will then show which expected numbers change.

### Two details worth knowing for the presentation
- **We average the exact category numbers, not the rounded ones.** Riverside Dental's exact average is 55.4, so 55. If we averaged the rounded numbers (72, 40, 78, 30, 38, 75) we'd get 55.5, so 56, which doesn't match. Rounding at the end keeps it accurate.
- **We round 0.5 up**, like people expect. Python's built-in `round()` rounds 12.5 down to 12, which would look like a bug.

## For the partner: the functions to call

Everything from the PLAN.md contract is there with the same names, plus a few additions:

| Function | What it gives back |
|---|---|
| `load_questions(path)` | DataFrame of 30 questions. `critical` is True/False. |
| `load_answer_file(path)` *(new)* | dict: `organization`, `assessor`, `date`, `answers`, `problems` |
| `validate_info(org, assessor, date)` *(new)* | list of problems with the details (blank org, bad date) |
| `validate_answers(questions, answers)` | list of problems; empty = OK |
| `score_assessment(questions, answers)` | dict: `category_scores`, `overall`, `level`, `critical_findings`, `escalated`, plus `score_level` *(new)* |
| `recommend(questions, answers, top_n=5)` | list of dicts: `rank`, `question_id`, `category`, `answer`, `weight`, `critical`, `recommendation` |
| `compare_results(old, new)` *(new)* | DataFrame: category, old %, new %, change. Only needed if you compare results in memory instead of from the database. |
| `report.export_report(org, result, recs, path, date=None, assessor=None)` | writes the CSV, returns the path |
| `report.default_report_path(org, date)` *(new)* | e.g. `reports/Riverside_Dental_2026-11-01.csv` |

`answers` is always a dict like `{"PW1": "No", "PW2": "Partially", ...}`.
`category_scores` values have one decimal (72.2). Store those in `category_scores.risk_pct`.

Suggested Submit button order: `validate_info` + `validate_answers` -> show problems and stop if any -> `score_assessment` -> `recommend` -> `database.save_assessment`.

## Test evidence: expected vs. actual (run Dec 8)

| # | Expected (PLAN.md) | Actual | Pass? |
|---|---|---|---|
| T1 secure_org | 0, Low, 0 findings, no recs, all categories 0 | 0, Low, 0 findings, no recs, all 0.0 | Pass |
| T2 vulnerable_org_v1 | 55, High; 72/40/78/30/38/75; findings PW1, DP1, EA1; recs PW1, DP1, EA1, PW2, PW4 | 55, High; 72.2/40.0/77.8/30.0/37.5/75.0; findings PW1, DP1, EA1; recs PW1, DP1, EA1, PW2, PW4 | Pass |
| T3 vulnerable_org_v2 + compare | 34, Moderate, 0 findings; Password 72 to 28, Data 78 to 33, Awareness 75 to 38; other 3 unchanged; overall down 21 | 34, Moderate, 0 findings; 27.8, 33.3, 37.5; other 3 change 0; overall change -21 | Pass |
| T4 two_critical_gaps | 11, raised to High, findings PW1, DP1; recs PW1, DP1 | 11, score level Low, level High, escalated = True; findings PW1, DP1; recs PW1, DP1 | Pass |
| T5 bad_input | Refused; lists missing AC3, missing SU2, NW2 invalid "Maybe"; no crash | Exactly those 3 messages; scoring refuses (nothing to save) | Pass |
| T6 blank answer (logic part) | Refused, names the question | "PW3 has not been answered." | Pass |
| T7 blank org (logic part) | Refused with a message | "Organization name is required." | Pass |
| T9 export | CSV in reports/ with org, date, 55, High, 6 categories, 5 recs | `reports/Riverside_Dental_2026-11-01.csv` has all of these | Pass |

T6 and T7 still need checking in the GUI, and T8 (still there after restart) is the database's job. Those get tested on Friday after we combine.

Extra tests beyond the plan (all pass): 1 critical finding doesn't escalate; Critical never gets lowered; "Partially" on a critical question isn't a finding; " yes " is accepted; level cutoffs at 24/25/50/75; bad date; unknown question ID; missing file; wrong columns; two orgs in one file; empty file; report says "Raised from Low".

## Kept / rejected (my part, Dec 8)

| Idea | Kept or rejected | Why |
|---|---|---|
| All rules in one settings block at the top of scoring.py | Kept | Easy to change any rule in one place later. |
| Average exact category %s, round at the end | Kept | Rounding first gives 56 instead of 55. |
| Round 0.5 up instead of Python's round() | Kept | Python's round() turns 12.5 into 12. |
| Category % with one decimal | Kept | More honest; the GUI can still show whole numbers. |
| Answers case- and space-insensitive | Kept | "yes" in a hand-made CSV shouldn't fail. |
| Show `score_level` and `level` separately | Kept | Lets the app explain *why* the level went up (T4). |
| Extra functions (`load_answer_file`, `validate_info`, `compare_results`) | Kept | Import and blank-org checks needed a home. Only adds to the contract, changes nothing. |
| `score_file.py` terminal script | Kept | Lets us test and take screenshots before the GUI is done. Backup demo if the GUI breaks. |
| Same question listed twice with the same answer | Allowed | Harmless. Two *different* answers is flagged. |
| PDF report | Rejected | Needs a library outside stdlib/pandas/seaborn. CSV opens in Excel anyway. |
| One report file per section | Rejected | One CSV is simpler to find and hand in. |

## Still open
- Run T6, T7 and T8 in the GUI after combining on Friday.

(All 7 scoring rules were agreed by both partners on Dec 8.)
