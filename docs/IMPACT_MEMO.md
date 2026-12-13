# CyberShield: Strategic Impact Memo

**Team:** Layne and Joshua
**Project:** CyberShield, a cybersecurity risk check for small businesses
**Link:** https://github.com/LayneHall/CyberShield

## The user and the problem

Our user is the owner or office manager of a small business, like a dental office, a bakery or a small law firm. They usually don't have an IT person. They know cybersecurity matters, but they don't know where they stand or what to fix first.

CyberShield gives them a simple starting point. They answer 30 plain questions across 6 areas (passwords, network, data, access, updates and staff awareness). The app gives back one risk score out of 100, a risk level, a list of critical problems, and the top 5 things to fix first. It saves every assessment so they can come back in a month and see if things got better.

## What the app does

A user can fill out the questionnaire or import a CSV of answers, see a dashboard with their score and top 5 fixes, have it saved automatically, look up and compare past assessments, and export a report for Excel. These work together. Our sample business, Riverside Dental, scores 55 (High) in November and 34 (Moderate) in December, and the compare screen shows which areas improved.

## Design choices and why we made them

**Rules, not AI, decide the score.** This is an AI class, but we chose not to put an AI model inside the app. The scoring is 7 written rules, like "Unsure counts the same as No" and "2 or more critical findings raises the level to at least High." That means the same answers always give the same score, and we can explain every number.

**Top 5, not all 30.** Every question not answered "Yes" makes a recommendation, but we only show the top 5, sorted by critical first, then by weight. Someone with 20 problems doesn't need 20 to-dos. They need to know where to start.

**"Unsure" counts as risk.** If you don't know whether you have backups, you can't count on them, so this pushes the owner to find out.

**Critical problems can't hide in an average.** A business could answer Yes on almost everything and still have no MFA and no backups. Its average would look Low. Our escalation rule raises it to High, and the dashboard says why. Our "Lakeside Law Office" sample shows this: score 11, but the level is High.

**Bad input gets a clear message, not a crash.** If an imported file has a typo like "Maybe" or is missing questions, the app lists each problem by question ID and saves nothing.

**Simple and local.** It's all Python: standard library, pandas and seaborn (seaborn uses matplotlib behind the scenes to draw the chart). Data stays on the user's computer in SQLite, with no accounts or internet needed.

## The tie to "Brain Fry"

The article we used is "When Using AI Leads to 'Brain Fry'" by Julie Bedard and others from BCG, published in Harvard Business Review on March 5, 2026. They surveyed 1,488 US workers and describe "AI brain fry" as mental fatigue from using or overseeing AI tools beyond what a person can handle. Workers who had to oversee a lot of AI output reported more mental fatigue and information overload, and the researchers linked brain fry to more errors, decision fatigue and wanting to quit. One finding that stuck with us was that productivity went up with a second AI tool but started to drop by the fourth.

That connects to our project in two ways.

First, our users are already overloaded. A small business owner doesn't need another tool that produces a wall of output they have to check. That's why CyberShield gives one number, one level and five next steps, and why the results come from fixed rules instead of an AI the owner would have to double-check. We tried to design for less mental load, not more.

Second, it matched how we built it. We each worked with AI agents, and at one point we had two AI-written versions of the scoring code that gave different answers (34 vs. 35 on the same file). Checking which one was right was exactly the kind of oversight work the article describes. We fixed it by keeping one version, the one backed by tests and rules we both agreed on, and dropping the other. The tests did the checking so we didn't have to keep re-reading AI code.

## Impact and limits

CyberShield isn't a real security audit, and every report says so. But it turns "we should probably do something about security" into a short, ranked list a non-expert can act on this week, plus a way to show progress. Next we'd add industry-specific question sets.

---

*Source: Julie Bedard, Matthew Kropp, Megan Hsu, Olivia Karaman, Jason Hawes and Gabriella Kellerman, "When Using AI Leads to 'Brain Fry'," Harvard Business Review, March 5, 2026. https://hbr.org/2026/03/when-using-ai-leads-to-brain-fry*
