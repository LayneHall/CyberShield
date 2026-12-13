# Submission Checklist (checked Dec 13)

Due **Tue Dec 15, 2026, 9:30am**.

## The app

| Requirement | Status | Where |
|---|---|---|
| Clear user and problem | Done | Small business owner with no IT person who doesn't know what to fix first. `IMPACT_MEMO.md`, slide 2 |
| At least 3 user actions that work together | Done (5) | Take or import an assessment → see dashboard → saved automatically → history and compare → export report |
| Loads or accepts data | Done | Questions load from `data/questions.csv`. Assessments can be imported from a CSV or typed into the form |
| Saves something lasting | Done | SQLite database `cybershield.db`, plus exported CSV reports |
| At least 2 rules | Done (7) | Settings block at the top of `scoring.py`. Biggest two: Unsure counts as No, and 2+ critical findings raise the level to at least High |
| Handles a likely problem | Done | Bad import files, blank answers, blank name, bad date, report file locked. `bad_input.csv` is the demo |
| Tested: normal use, a different scenario, a problem case | Done | 26 automated tests, all pass. `TEST_EVIDENCE.md` |
| Python only: stdlib, pandas, seaborn | Done | Tkinter, sqlite3 and csv are standard library. `requirements.txt` lists pandas and seaborn only |
| Publicly accessible | Done | https://github.com/LayneHall/CyberShield is public (checked Dec 13) |
| Sample data and instructions to run | Done | `sample_data/` (5 files) and the README |

## What we hand in

| Piece | Status | File |
|---|---|---|
| Public link | Ready | https://github.com/LayneHall/CyberShield |
| Strategic impact memo, 500-800 words, with design choices and Brain Fry tie | Draft ready (about 745 words) | `IMPACT_MEMO.md` |
| Test evidence, expected vs. actual | Ready, except the GUI hand-check column | `TEST_EVIDENCE.md`, `test_output.md` |
| AI use memo | Draft ready, has [blanks] | `AI_USE_MEMO.md` |
| Contribution note from each of us | Drafts ready, each person confirms | `CONTRIBUTIONS.md` |
| Presentation, 5-8 min, both speak | Outline and speaker notes ready (about 7 min) | `PRESENTATION.md` (plus slides) |

## Still to do (both of us)

1. **Joshua:** fill in the AI tool you used in `AI_USE_MEMO.md` and `CONTRIBUTIONS.md`, and check your contribution note.
2. **Layne:** check your contribution note and read both memos out loud once. Change anything that doesn't sound like you.
3. **Both:** write 1-2 sentences each for "What we learned about working with AI" in the AI use memo.
4. **One of us, on a real Windows or Mac computer:** download the repo fresh, follow the README exactly, and fill in the "What we saw" column in `TEST_EVIDENCE.md`. Take 2-3 screenshots (dashboard, compare, bad_input error) for the slides and test evidence.
5. **Both:** read the Brain Fry article itself if you can get to it (HBR, "When Using AI Leads to 'Brain Fry'", March 5, 2026). Our summary came from BCG's announcement and news coverage, since the full article is behind HBR's paywall.
6. **Both:** rehearse the talk twice and time it. Aim for about 7 minutes.
7. **Demo day:** the demo runs on the professor's computer. Follow `DEMO_DAY.md`: ask the professor ahead of time if Python is installed, set it up early, and bring a backup laptop with the app running plus a screen recording.
