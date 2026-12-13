# Presentation Plan (target 7 minutes, limit 5-8)

Split: **Layne** about 3.5 min, **Joshua** about 3.5 min. Both of us speak, and we hand off 4 times.

| # | Slide | Who | Time | Running total |
|---|---|---|---|---|
| 1 | CyberShield (title) | Layne | 0:15 | 0:15 |
| 2 | The user and the problem | Layne | 0:45 | 1:00 |
| 3 | What it does | Layne | 0:20 | 1:20 |
| 4 | How the scoring works | Layne | 1:00 | 2:20 |
| 5 | Live demo | Joshua | 2:00 | 4:20 |
| 6 | When the input is bad | Layne | 0:30 | 4:50 |
| 7 | Test results | Layne | 0:40 | 5:30 |
| 8 | Design choices | Joshua | 0:40 | 6:10 |
| 9 | The Brain Fry tie | Joshua | 0:40 | 6:50 |
| 10 | What's next / thanks | Joshua | 0:15 | 7:05 |

If we run long, shorten the demo (skip export). If we run short, Layne can walk through the Riverside math on slide 4.

**Before we present:** the demo runs on the professor's computer, so follow `DEMO_DAY.md` to set it up there first. Once it's running, delete `cybershield.db` so history starts empty, and have the `sample_data` folder ready.

**Backup:** our own laptop with the app already running, plus a 2-minute screen recording of the demo. If the live setup fails, switch to the backup and keep going. Don't troubleshoot in front of the class. `python score_file.py sample_data/vulnerable_org_v1.csv` also works as a last resort if only the window breaks.

---

## 1. CyberShield (Layne, 0:15)
**On the slide:** CyberShield. A cybersecurity risk check for small businesses. Layne and Joshua.

**Say:** "Hi, we're Layne and Joshua, and this is CyberShield. It's a quick cybersecurity check-up for small businesses that don't have an IT person."

## 2. The user and the problem (Layne, 0:45)
**On the slide:** Who: owner or office manager of a small business (dental office, bakery, small law firm). Problem: they know security matters but don't know where they stand or what to fix first.

**Say:** "Our user is someone like the office manager at a dental office. They're not technical, and there's nobody on staff for IT. They know they should do something about security, but every checklist they find is either way too technical or trying to sell them something. So they don't know where they stand, and they don't know what to fix first. That's the problem we're solving."

## 3. What it does (Layne, 0:20)
**On the slide:** 30 questions, 6 areas → one score out of 100, a risk level, critical problems, top 5 fixes. Saves every check so you can compare over time.

**Say:** "You answer 30 plain-English questions in 6 areas, or import them from a file. You get one score, a risk level, the critical problems, and the 5 things to fix first. It saves every assessment so you can see if you're getting better."

## 4. How the scoring works (Layne, 1:00)
**On the slide:** Yes 0, Partially 1, No 2, Unsure 2 (× question weight). Category % = points ÷ worst possible. Overall = average of 6 categories. 0-24 Low, 25-49 Moderate, 50-74 High, 75+ Critical. 2+ critical findings = at least High. Top 5: critical first, then by weight.

**Say:** "Here's how the score works. These are fixed rules, not AI, so the same answers always give the same score. Each answer gets points: Yes is zero, Partially is 1, No is 2. Unsure also counts as 2, because if you don't know you have backups, you can't count on them. Important questions count more. Each category becomes a percent, and the overall score is the average. Then there's one more rule: six questions are critical, like MFA and backups. If you miss two or more of those, you're at least High risk no matter what your average is. Otherwise a business could look Low while having no backups. The top 5 fixes are sorted critical first. Joshua's going to show you."

## 5. Live demo (Joshua, 2:00)
**On the slide:** (screenshot of the dashboard, in case the demo fails)

**Do and say:**
1. Import `vulnerable_org_v1.csv`. "This is Riverside Dental in November. 55 out of 100, High. Three critical issues, and here are the top 5 fixes, with MFA first."
2. Point at the category bars. "Data protection and passwords are the worst."
3. Import `vulnerable_org_v2.csv`. "Same office a month later, after they fixed some things. Down to 34, Moderate."
4. History tab, search "Riverside Dental", Ctrl-click both, Compare. "Overall went down 21 points. Passwords, data and staff training all improved. The other three stayed the same, which tells them where to look next."
5. Export report (if there's time). "And they can export this to Excel to hand to whoever does their IT."

**If the app won't run on the professor's computer:** switch to the backup laptop, or play the screen recording and talk over it.

## 6. When the input is bad (Layne, 0:30)
**On the slide:** `bad_input.csv`: "Maybe" as an answer, 2 questions missing → app lists all 3 problems, saves nothing, doesn't crash.

**Do:** Import `bad_input.csv` (Joshua can stay on the keyboard).

**Say:** "A likely problem is someone hand-editing a file and making a mistake. This one has 'Maybe' as an answer and two questions missing. Instead of crashing or saving a wrong score, it tells you exactly what's wrong, by question number, and saves nothing."

## 7. Test results (Layne, 0:40)
**On the slide:** 26 automated tests, all pass. Normal use: secure org = 0 Low; Riverside = 55 High. Different scenario: one month later = 34 Moderate; Lakeside Law = 11 but raised to High. Problem cases: bad file, blank answer, blank name, wrong date and more.

**Say:** "Before we wrote any code, we wrote down what each sample file should score. Then we built 26 automated tests that check those exact numbers. They cover normal use, different scenarios like the improvement over time and the escalation rule, and problem cases. All 26 pass, and they run in about two seconds. That's also how we checked the AI's work: if the code didn't give 55 for Riverside, the code was wrong."

## 8. Design choices (Joshua, 0:40)
**On the slide:** Rules, not AI, inside the app. Top 5, not 30. Unsure = risk. Clear errors instead of crashes. Local and free: Python, pandas, seaborn, SQLite.

**Say:** "A few choices we made on purpose. No AI model inside the app, so every number can be explained. Only the top 5 fixes, so it's not overwhelming. Errors get a plain message instead of a crash. And it's all local. Your answers stay in a file on your computer, with no account and no internet."

## 9. The Brain Fry tie (Joshua, 0:40)
**On the slide:** HBR, March 2026 (Bedard et al., BCG): "AI brain fry" = mental fatigue from using or overseeing too much AI. More oversight → more fatigue, errors, decision fatigue. Our response: one score, five steps, nothing to double-check.

**Say:** "The Brain Fry article from Harvard Business Review found that people who have to oversee a lot of AI output get mentally fried. They make more errors and want to quit more. We saw that ourselves. At one point we had two AI-written versions of the scoring that gave different answers, and figuring out which was right was exactly that kind of draining work. So we kept one version, backed by tests. And we designed the app the same way: a busy owner gets one score and five steps, not a wall of output they have to check."

## 10. What's next (Joshua, 0:15)
**On the slide:** Next: industry-specific question sets, reminders to reassess. github.com/LayneHall/CyberShield. Thanks! Questions?

**Say:** "Next we'd add question sets for specific industries and reminders to re-check every few months. The code and sample data are on GitHub. Thanks! Any questions?"

---

## Likely questions
See the "Questions we might get" section at the end of `CODE_EXPLAINER.md`.
