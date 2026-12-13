# CyberShield: AI Use Memo

**Team:** Layne and Joshua

> Draft. We'll each give this a final read and tweak the wording before we submit.

## Short version

We used AI agents a lot, the way our professor's process lays out: plan together, explore separately with agents, combine and keep or reject, then iterate. AI wrote a big share of the first-draft code. We decided the idea, the rules, the expected test results and what to keep. Tests we wrote the answers to *before* the code existed were how we checked the AI's work, instead of trusting it.

There's no AI inside the app itself. The score comes from 7 fixed rules, so the same answers always give the same result and we can explain every number.

## What we used AI for, step by step

**1. Planning (Dec 8).** Joshua wrote the CyberShield idea. Layne used Claude to turn it into a plan: who does what each day, the data format for the CSV files, the function names our two halves would share, and 9 test cases with exact expected numbers. We both reviewed the scoring rules and agreed on them before anyone wrote code. Claude also checked the plan against the assignment and caught gaps, like the repo needing to be public and needing sample data.

**2. Exploring separately (Dec 8-12).**
- **Layne:** used Claude to build the scoring, recommendations, report export and tests on the `layne-logic` branch. Layne checked the results against the expected numbers we'd agreed on, and all of them matched.
- **Joshua:** used ChatGPT to build the Tkinter screens, the SQLite database and the seaborn chart. Because Layne's half wasn't in his folder yet, his AI also wrote stand-in scoring code and sample data so the screens had something to run on. His own README said to replace those with Layne's versions.

**3. Combining (Dec 13).** Claude merged Joshua's zip with Layne's branch into one app (GitHub PR #1), ran all the tests, clicked through every sample file in the app under a virtual display, and fixed 3 small bugs where the two halves met. Layne reviewed it and approved the merge.

**4. Writing (Dec 13).** Claude drafted this memo, the impact memo, the test evidence and the slide outline from our notes and the repo. We read through them and changed anything that didn't match what we actually did or think.

## How we checked the AI's work

- **Expected answers first.** Every main test case had its expected score written down on Dec 8. If the AI's code didn't hit 55 for Riverside Dental, the code was wrong, not the test.
- **26 automated tests.** They run in about 2 seconds, so we could re-check after every change instead of re-reading code.
- **Comparing two AI versions.** When Joshua's stand-in scoring gave 35 on a file where ours gave 34, the tests told us which one followed our agreed rules.
- **Reading the code ourselves.** We both went through `docs/CODE_EXPLAINER.md` so we can explain each part without the AI.

## What we kept and what we rejected

| Idea | Where it came from | Kept or rejected | Why |
|---|---|---|---|
| 30 questions, 6 categories | Joshua's plan | Kept | Clear and the questions were already written. |
| Questions stored in a CSV | Plan with Claude | Kept | Counts as loading data and is easy to edit. |
| "Unsure" counts the same as "No" | Plan, agreed by both | Kept | If you're unsure, you probably can't count on it. |
| 2+ critical findings raise the level to at least High | Plan, agreed by both | Kept | Stops a low average from hiding big gaps. |
| All rules in one settings block | Claude (Layne's half) | Kept | Change any rule in one place. |
| Average the exact category numbers, round at the end | Claude (Layne's half) | Kept | Rounding first gives 56 instead of 55 for Riverside. |
| Round 0.5 up instead of Python's `round()` | Claude (Layne's half) | Kept | Python turns 12.5 into 12, which looks like a bug. |
| `score_file.py` command-line scorer | Claude (Layne's half) | Kept | Testing before the GUI existed, and a backup demo. |
| Tkinter GUI, SQLite database, seaborn chart | Joshua's AI | Kept | This is the app's front end and memory. |
| Joshua's stand-in scoring, report, questions and sample data | Joshua's AI | **Rejected** | His README said to swap them out, and they gave different numbers (35 vs. 34, 10 vs. 11). Two versions of the same rules is a bug waiting to happen. |
| Joshua's draft database test | Joshua's AI | Kept, adapted | Changed to use our agreed sample data. |
| 3 fixes where the halves met (export date was dropped, " yes " passed checks but failed the database, Critical level not shown in red) | Claude while combining | Kept | Each was a real bug we could reproduce. |
| PDF report | Idea during planning | **Rejected** | Needs a library outside the allowed list. CSV opens in Excel anyway. |
| Showing the chart with matplotlib inside the window | Considered | **Rejected** | We'd have to import matplotlib directly. Seaborn saves a PNG instead, and the window draws its own bars. |
| An AI model inside the app to give advice | Considered | **Rejected** | Answers could change from run to run and would be hard to check. Fixed rules are explainable. |
| Step-by-step pace with screenshots at every step | Joshua's plan | **Rejected** | Only one week. Screenshots during testing instead. |

## Libraries

Only Python's standard library (Tkinter, sqlite3, csv), pandas and seaborn. Seaborn uses matplotlib behind the scenes to draw, but our code never imports matplotlib itself.

## What we learned about working with AI

**Layne:** The most useful thing I did all project was write down the expected numbers before any code existed. When Joshua's ChatGPT version of the scoring said 35 and mine said 34 for the same file, I didn't have to argue about which one was right. The tests just told us. AI is fast at writing code, but it will happily write a second version of something you already have, and it won't tell you the two disagree.

**Joshua:** Building the screens before Layne's half was done meant ChatGPT had to invent stand-in scoring just so I had something to click on. That worked for testing the layout, but it also meant we had two versions of the same rules. The bugs we did hit were all in the spots where our two halves met, like a " yes " with extra spaces passing one check and failing the database. Agreeing on the function names and file format on day one is the reason combining took one afternoon instead of a weekend.

**Both of us:** AI didn't save us from having to understand the code. It moved the work from typing to checking. Having tests and one shared plan made the checking quick instead of draining, which is pretty much what the Brain Fry article warns about.
