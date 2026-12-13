# Contribution Notes

> Drafts. Each of us gives our own note a quick read and tweaks anything before we submit.

## Layne

I handled the "brain" of the app: the questionnaire, the scoring, the recommendations, the report export and the testing.

- Turned Joshua's idea into a working plan with Claude: the daily schedule, the CSV data format, the function names our two halves would share, and 9 test cases with expected results written down before any code.
- Built `scoring.py`: loading and checking the 30 questions, checking answers (including bad files), the 7 scoring rules, the escalation rule and the top 5 recommendations.
- Built `report.py` (CSV export) and `score_file.py` (score a file from the terminal).
- Wrote the 5 sample answer files and 21 of the 26 automated tests.
- Kept the kept/rejected log, reviewed the combined code before it was merged, and put together the impact memo and test evidence (drafted with Claude).
- In the presentation: slides 1 and 2, and the testing half of slide 4.

## Joshua

I came up with the CyberShield idea and built the part people actually see and click: the screens, the database and the chart.

- Wrote the original CyberShield plan: the user (small businesses), the 6 categories, and the overall design.
- Built `app.py`, the Tkinter app with three pages: New assessment (with Import CSV), Risk dashboard, and History & compare.
- Built `database.py`: SQLite tables for assessments, answers and category scores, plus save, history, reopen and compare.
- Built `dashboard.py`: the seaborn risk-by-category chart.
- Wrote the first draft of the database test, which we adapted to use our shared sample data.
- Integration: wiring the buttons to Layne's scoring functions.
- In the presentation: the live demo (slide 3) and the Brain Fry half of slide 4.

## Help from AI

Claude helped plan, wrote first drafts of Layne's code, combined both halves into one app (fixing 3 small bugs where they met), and drafted these write-ups. Joshua used ChatGPT for his first drafts. Details are in the AI use memo.
