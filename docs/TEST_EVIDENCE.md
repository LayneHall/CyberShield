# CyberShield: Test Evidence (Expected vs. Actual)

**Run on:** Dec 13, 2026, from `main` (after PR #1 merged)
**Setup:** Python 3.13, pandas 3.0.5, seaborn 0.13.2
**Result:** all 26 automated tests pass (`python -m unittest -v`). Full raw output is in [test_output.md](test_output.md).

How to repeat it yourself:

```
python -m pip install -r requirements.txt
python -m unittest -v
python score_file.py sample_data/vulnerable_org_v1.csv
```

The assignment asks for three kinds of tests. Here's how ours line up:

| Assignment asks for | Our tests |
|---|---|
| Normal use | T1 secure org, T2 vulnerable org, T8 save and reopen, T9 export |
| A different scenario | T3 same business a month later + compare, T4 escalation rule |
| A problem case | T5 bad input file, T6 blank answer, T7 blank organization, plus 9 more |

## Main test cases

These are the cases we agreed on in our plan before splitting up the work. "Expected" was written down on Dec 8 before the code existed.

| # | Type | Input | Expected | Actual | Pass? |
|---|---|---|---|---|---|
| T1 | Normal | `secure_org.csv` (Maple Street Bakery, all Yes) | Score 0, Low, 0 critical findings, no recommendations | 0, Low, no findings, "None. Every question was answered Yes." All 6 categories 0.0 | Pass |
| T2 | Normal | `vulnerable_org_v1.csv` (Riverside Dental, Nov 1) | 55, High. Categories 72/40/78/30/38/75. Critical findings PW1, DP1, EA1. Top recs PW1, DP1, EA1, PW2, PW4 | 55, High. 72.2/40.0/77.8/30.0/37.5/75.0. Findings PW1, DP1, EA1. Recs PW1, DP1, EA1, PW2, PW4 | Pass |
| T3 | Different scenario | `vulnerable_org_v2.csv` (same business, Dec 1), then compare to T2 | 34, Moderate, 0 findings. Password 72 to 28, Data 78 to 33, Awareness 75 to 38. Other 3 unchanged. Overall down 21 | 34, Moderate, no findings. Compare: Password 72.2 to 27.8 (-44.4), Data 77.8 to 33.3 (-44.5), Awareness 75.0 to 37.5 (-37.5), Network/Access/Updates change 0.0. 55 to 34 = -21 | Pass |
| T4 | Different scenario | `two_critical_gaps.csv` (Lakeside Law Office) | Score 11 would be Low, but 2 critical findings raise it to High. Findings PW1, DP1 | 11, "Raised from Low because of 2 critical findings", level High. Findings PW1, DP1. Recs PW1, DP1 | Pass |
| T5 | Problem | `bad_input.csv` (has "Maybe", missing 2 answers) | Refused with no crash. Lists NW2 invalid "Maybe", missing AC3, missing SU2. Nothing saved | Exactly those 3 messages: `NW2 has invalid answer "Maybe"`, `Missing answer for AC3.`, `Missing answer for SU2.` Nothing saved | Pass |
| T6 | Problem | One answer left blank | Refused, names the question | "PW3 has not been answered." | Pass (logic). GUI: see below |
| T7 | Problem | Organization name blank | Refused with a message | "Organization name is required." (scoring and database both refuse) | Pass (logic). GUI: see below |
| T8 | Normal | Save T2, close and reopen the database | Still there with the same score, level, 30 answers and 6 categories | Same score, level, 30 answers and 6 category scores after reopening | Pass |
| T9 | Normal | Export T2 report | CSV in `reports/` with org, date, 55, High, 6 categories, 5 recs | `reports/Riverside_Dental_2026-11-01.csv` has all of these plus the disclaimer | Pass |

## Extra tests (beyond the plan)

All of these pass. They check the edges of our rules and other things likely to go wrong.

| What we tested | Expected | Actual |
|---|---|---|
| Only 1 critical finding | Level is not raised | Not raised |
| Already Critical with 2+ findings | Stays Critical (rule never lowers a level) | Stays Critical |
| "Partially" on a critical question | Not a critical finding | Not counted |
| Answer typed as " yes " | Treated as "Yes" | Accepted |
| Level cutoffs at 24, 25, 50, 75 | Low, Moderate, High, Critical | Matches |
| Date typed as "12/01/2026" | Refused | Refused, asks for YYYY-MM-DD |
| Unknown question ID "ZZ9" | Refused | Refused, names ZZ9 |
| Answer file missing, empty, wrong columns, or two businesses in one file | Clear message, no crash | Clear message each time |
| Question file missing | Clear message | Clear message |
| Report for an escalated result | Says why the level went up | "Raised from Low..." is in the CSV |
| Database: blank org, invalid answer, unknown ID, comparing two different businesses | Refused, nothing half-saved | All refused, failed save rolled back |
| Dashboard chart | PNG file is created | Valid PNG saved |

## Checked by hand in the app (GUI)

The automated tests cover the logic. The window itself has to be clicked through. Claude ran the app under a virtual display on Dec 13 and got the same results as above (0 Low, 55 High, 34 Moderate, 11 High escalated, bad_input rejected with 3 messages, history and reopen working, chart saved).

**We still need to do this on a real Windows or Mac computer before submitting.** Fill in the last column with what actually shows up on screen. If something doesn't match, write down what you saw, because a mismatch you found is better evidence than a blank.

| Step | Expected | What we saw |
|---|---|---|
| Import `secure_org.csv` | Dashboard: 0/100, Low, no critical issues | |
| Import `vulnerable_org_v1.csv` | 55/100, High (in red), 3 critical issues, 5 next steps | |
| Import `vulnerable_org_v2.csv` | 34/100, Moderate | |
| Import `two_critical_gaps.csv` | 11/100, High, pink warning box about critical findings | |
| Import `bad_input.csv` | "Import failed" box listing the 3 problems; nothing saved | |
| T6: fill in the form, leave one question blank, Submit | Message says how many questions still need an answer and jumps to that category | |
| T7: leave Organization blank, Submit | "Enter your organization and your name before submitting." | |
| History: search "Riverside Dental", Ctrl-click both rows, Compare | Overall 55 to 34 (-21 points); Password, Data and Awareness go down, the other 3 show 0.00 | |
| Close the app, reopen, search again | Both assessments are still there (T8) | |
| Export report | Save dialog, then "Report saved." | |
