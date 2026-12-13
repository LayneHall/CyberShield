# Presentation Plan (4 slides, about 7 minutes, limit 5-8)

Layne speaks for about 3 minutes 15 seconds and Joshua for about 3 minutes 30 seconds. The slides are in `docs/presentation/` (PowerPoint with speaker notes, plus a PDF).

| # | Slide | Who | Time | Running total |
|---|---|---|---|---|
| 1 | CyberShield: the user and the problem | Layne | 1:00 | 1:00 |
| 2 | How the scoring works | Layne | 1:15 | 2:15 |
| 3 | Live demo (including the bad file) | Joshua | 2:30 | 4:45 |
| 4 | Tests, what we learned, Brain Fry | Layne, then Joshua | 2:00 | 6:45 |

If you run long, skip the Compare step in the demo. If you run short, Layne can walk through the Riverside math on slide 2.

**Before we present:** the demo runs on the professor's computer, so follow `DEMO_DAY.md` to set it up there first. Once it's running, delete `cybershield.db` so history starts empty, and have the `sample_data` folder ready.

**Backup:** bring our own laptop with the app already running, plus a 2-minute screen recording of the demo. If the live setup fails, switch to the backup and keep going. Don't troubleshoot in front of the class.

---

## 1. CyberShield: the user and the problem

LAYNE (1:00): “Hi, we’re Layne and Joshua, and this is CyberShield. Our user is someone like the office manager at a dental office. They’re not technical, and there’s nobody on staff for IT. They know they should do something about security, but everything they find is either way too technical or trying to sell them something. So they don’t know where they stand or what to fix first.
CyberShield fixes that. You answer 30 plain-English questions in 6 areas, or import them from a file. You get one score out of 100, a risk level, and the 5 things to fix first. It saves every check so you can see if you’re getting better.”

## 2. How the scoring works

LAYNE (1:15): “Here’s how the score works. These are fixed rules, not AI, so the same answers always give the same score. Each answer gets points: Yes is zero, Partially is 1, No is 2. Unsure also counts as 2, because if you don’t know you have backups, you can’t count on them. Important questions count more. Each category becomes a percent, and the overall score is the average. Then there’s one more rule: six questions are critical, like MFA and backups. If you miss two or more of those, you’re at least High risk no matter what your average is. Otherwise a business could look Low while having no backups. The top 5 fixes are sorted critical first. Joshua’s going to show you.”

If short on time, skip. If there’s extra time: Riverside Dental’s passwords category has a worst possible of 18 points. They got 13, so 72%. Average all six and you get 55.4, so 55, High.

## 3. Live demo

JOSHUA (2:30). Live in the app.
1. Import sample_data/vulnerable_org_v1.csv: “This is Riverside Dental in November. 55 out of 100, High. Three critical issues, and here are the top 5 fixes, with MFA first.”
2. Import vulnerable_org_v2.csv: “Same office a month later, after they fixed some things. Down to 34, Moderate.”
3. History tab, search “Riverside Dental”, Ctrl-click both rows, Compare: “Overall went down 21 points. Passwords, data and staff training all improved. The other three stayed the same, which tells them where to look next.”
4. Import bad_input.csv: “A likely problem is someone hand-editing a file and making a mistake. This one has ‘Maybe’ as an answer and two questions missing. Instead of crashing or saving a wrong score, it tells you exactly what’s wrong and saves nothing.”
BACKUP: if the app won’t run on the professor’s computer, don’t troubleshoot in front of the class. Say “we’ll switch to our backup” and use our laptop with the app already open, or play the screen recording and talk over it. If only the window breaks: python score_file.py sample_data/vulnerable_org_v1.csv

## 4. Tests, what we learned, and the Brain Fry tie

LAYNE (1:00): “Before we wrote any code, we wrote down what each sample file should score. Then we built 26 automated tests that check those exact numbers: normal use, different scenarios like the improvement over time and the escalation rule, and problem cases like the bad file you just saw. All 26 pass, and they run in about two seconds. That’s also how we checked the AI’s work: if the code didn’t give 55 for Riverside, the code was wrong.”

JOSHUA (1:00): “That ties into the Brain Fry article from Harvard Business Review. It found that people who have to oversee a lot of AI output get mentally fried. They make more errors and want to quit more. We saw that ourselves. At one point we had two AI-written versions of the scoring that gave different answers, and figuring out which was right was draining. So we kept one version, backed by tests. We designed the app the same way. No AI inside it, just fixed rules, so a busy owner gets one score and five steps, not a wall of output to check. Thanks! Any questions?”

Source: Bedard et al., “When Using AI Leads to ‘Brain Fry’,” Harvard Business Review, March 5, 2026 (BCG survey of 1,488 US workers).

---

## Likely questions
See the "Questions we might get" section at the end of `CODE_EXPLAINER.md`.
