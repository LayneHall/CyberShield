"""CyberShield scoring: load questions, check answers, score, apply rules, recommend.

Owner: Layne. The GUI (app.py) and database (database.py) call these functions.

How it fits together:
    questions = load_questions("data/questions.csv")
    info = load_answer_file("sample_data/vulnerable_org_v1.csv")   # or answers from the GUI
    problems = validate_answers(questions, info["answers"])
    if not problems:
        result = score_assessment(questions, info["answers"])
        recs = recommend(questions, info["answers"])

Only standard library + pandas.
"""

from datetime import datetime
import math

import pandas as pd


# ---------------------------------------------------------------------------
# RULE SETTINGS. All the scoring rules live here so they are easy to change
# once both partners agree on them. Nothing below this block needs to change.
# ---------------------------------------------------------------------------

# Rule 1: points per answer. Higher = more risk. "Unsure" counts the same as "No".
ANSWER_POINTS = {"Yes": 0, "Partially": 1, "No": 2, "Unsure": 2}
MAX_POINTS = max(ANSWER_POINTS.values())  # worst possible answer (2)

# Rule 4: risk level cutoffs. A score at or above the number gets that level.
LEVELS = [(75, "Critical"), (50, "High"), (25, "Moderate"), (0, "Low")]

# Rule 5: answers on a critical question that count as a "critical finding".
CRITICAL_FINDING_ANSWERS = {"No", "Unsure"}

# Rule 6: escalation. This many critical findings raises the level to at least ESCALATE_TO.
ESCALATION_MIN_FINDINGS = 2
ESCALATE_TO = "High"

# Rule 7: how many recommendations to show by default.
TOP_N = 5

# Columns we expect in the two kinds of CSV file.
QUESTION_COLUMNS = ["question_id", "category", "question", "weight", "critical", "recommendation"]
ANSWER_FILE_COLUMNS = ["organization", "assessor", "date", "question_id", "answer"]

# Order of levels from least to most risky, used to compare levels.
LEVEL_ORDER = [name for _, name in sorted(LEVELS)]  # ["Low", "Moderate", "High", "Critical"]


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def round_half_up(x):
    """Round 55.5 to 56 like people expect. (Python's round() would give 56 but
    turns 12.5 into 12, which looks like a bug to a user.)"""
    return int(math.floor(x + 0.5))


def clean_answer(raw):
    """Turn ' yes ' or 'YES' into 'Yes'. Returns '' for blanks so we can flag them."""
    if raw is None or (isinstance(raw, float) and math.isnan(raw)):
        return ""
    text = str(raw).strip()
    for valid in ANSWER_POINTS:
        if text.lower() == valid.lower():
            return valid
    return text  # left as-is so the error message shows what the user typed


def level_for_score(score):
    """Rule 4: map a 0-100 score to Low / Moderate / High / Critical."""
    for cutoff, name in LEVELS:
        if score >= cutoff:
            return name
    return LEVELS[-1][1]


# ---------------------------------------------------------------------------
# 1. Loading data
# ---------------------------------------------------------------------------

def load_questions(path):
    """Read the question bank CSV into a DataFrame.

    Raises ValueError with a plain message if the file is missing or broken,
    so the GUI can show it instead of crashing.
    """
    try:
        questions = pd.read_csv(path, dtype=str)
    except FileNotFoundError:
        raise ValueError(f"Question file not found: {path}")
    except pd.errors.EmptyDataError:
        raise ValueError(f"Question file is empty: {path}")

    missing = [c for c in QUESTION_COLUMNS if c not in questions.columns]
    if missing:
        raise ValueError(f"Question file is missing column(s): {', '.join(missing)}")

    questions = questions[QUESTION_COLUMNS].copy()
    for col in QUESTION_COLUMNS:
        questions[col] = questions[col].str.strip()

    if questions["question_id"].duplicated().any():
        dupes = questions.loc[questions["question_id"].duplicated(), "question_id"].tolist()
        raise ValueError(f"Question file has duplicate question_id(s): {', '.join(dupes)}")

    questions["weight"] = pd.to_numeric(questions["weight"], errors="coerce")
    bad_weight = questions[~questions["weight"].isin([1, 2, 3])]
    if not bad_weight.empty:
        raise ValueError("Weight must be 1, 2 or 3 for: " + ", ".join(bad_weight["question_id"]))
    questions["weight"] = questions["weight"].astype(int)

    # "Y" / "N" becomes True / False
    questions["critical"] = questions["critical"].str.upper().eq("Y")
    return questions.reset_index(drop=True)


def load_answer_file(path):
    """Read one assessment from an answer CSV (the 'Import' button).

    Returns a dict:
        organization, assessor, date  -> taken from the file
        answers   -> {question_id: answer}
        problems  -> list of messages about the FILE itself (wrong columns,
                     two organizations, duplicate rows...). Empty = file is OK.
    Answer problems (missing questions, "Maybe") are checked later by validate_answers.
    """
    info = {"organization": "", "assessor": "", "date": "", "answers": {}, "problems": []}

    try:
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
    except FileNotFoundError:
        info["problems"].append(f"File not found: {path}")
        return info
    except pd.errors.EmptyDataError:
        info["problems"].append("The file is empty.")
        return info
    except pd.errors.ParserError as e:
        info["problems"].append(f"Could not read the file as CSV: {e}")
        return info

    df.columns = [c.strip().lower() for c in df.columns]
    missing = [c for c in ANSWER_FILE_COLUMNS if c not in df.columns]
    if missing:
        info["problems"].append(f"Missing column(s): {', '.join(missing)}")
        return info
    if df.empty:
        info["problems"].append("The file has headers but no answers.")
        return info

    df = df.apply(lambda col: col.str.strip())

    # One file = one assessment, so organization/assessor/date must be the same on every row.
    for col in ["organization", "assessor", "date"]:
        values = df[col].unique()
        if len(values) > 1:
            info["problems"].append(f"More than one {col} in the file: {', '.join(values)}")
        info[col] = values[0]

    info["problems"] += validate_info(info["organization"], info["assessor"], info["date"])

    # The same question twice is a problem only if the two answers disagree.
    dupes = df[df["question_id"].duplicated(keep=False)]
    for qid, group in dupes.groupby("question_id"):
        if group["answer"].nunique() > 1:
            info["problems"].append(f"{qid} is answered more than once with different answers.")

    info["answers"] = dict(zip(df["question_id"], df["answer"]))
    return info


# ---------------------------------------------------------------------------
# 2. Validation (the "handle a likely problem" requirement)
# ---------------------------------------------------------------------------

def validate_info(organization, assessor, date):
    """Check the details typed above the questions. Empty list = OK."""
    problems = []
    if not str(organization or "").strip():
        problems.append("Organization name is required.")
    if not str(assessor or "").strip():
        problems.append("Assessor name is required.")
    try:
        datetime.strptime(str(date or "").strip(), "%Y-%m-%d")
    except ValueError:
        problems.append(f"Date must be YYYY-MM-DD (got '{date}').")
    return problems


def validate_answers(questions, answers):
    """Check a set of answers against the question bank.

    answers is {question_id: answer}. Returns a list of messages,
    one per problem. An empty list means everything is OK to score and save.
    """
    problems = []
    valid_ids = list(questions["question_id"])

    for qid in valid_ids:
        if qid not in answers:
            problems.append(f"Missing answer for {qid}.")
            continue
        answer = clean_answer(answers[qid])
        if answer == "":
            problems.append(f"{qid} has not been answered.")
        elif answer not in ANSWER_POINTS:
            allowed = ", ".join(ANSWER_POINTS)
            problems.append(f'{qid} has invalid answer "{answer}" (must be {allowed}).')

    for qid in answers:
        if qid not in valid_ids:
            problems.append(f"Unknown question ID {qid}.")

    return problems


# ---------------------------------------------------------------------------
# 3. Scoring and rules
# ---------------------------------------------------------------------------

def answers_table(questions, answers):
    """Join answers onto the question bank and add points (rule 1).

    Handy for the GUI and the report too. Call validate_answers first.
    """
    table = questions.copy()
    table["answer"] = [clean_answer(answers.get(qid)) for qid in table["question_id"]]
    table["points"] = table["answer"].map(ANSWER_POINTS)
    table["weighted_points"] = table["points"] * table["weight"]
    table["weighted_max"] = MAX_POINTS * table["weight"]
    return table


def score_assessment(questions, answers):
    """Score a full set of valid answers.

    Returns a dict with:
        category_scores   {category: risk % (1 decimal)}, in question-file order
        overall           whole number 0-100 (average of the category %s)
        level             Low / Moderate / High / Critical (after escalation)
        score_level       the level the score alone would give (before escalation)
        critical_findings list of question_ids (critical question answered No/Unsure)
        escalated         True if rule 6 raised the level
    """
    problems = validate_answers(questions, answers)
    if problems:
        raise ValueError("Cannot score: " + " ".join(problems))

    table = answers_table(questions, answers)

    # Rule 2: category risk % = weighted points / weighted max * 100
    sums = table.groupby("category", sort=False)[["weighted_points", "weighted_max"]].sum()
    exact = sums["weighted_points"] / sums["weighted_max"] * 100

    # Rule 3: overall = average of the categories. We average the exact values,
    # not the rounded ones, so rounding doesn't stack up.
    overall = round_half_up(exact.mean())

    # Rule 4: level from the score
    score_level = level_for_score(overall)

    # Rule 5: critical findings
    is_finding = table["critical"] & table["answer"].isin(CRITICAL_FINDING_ANSWERS)
    findings = table.loc[is_finding, "question_id"].tolist()

    # Rule 6: escalation
    level = score_level
    escalated = False
    if len(findings) >= ESCALATION_MIN_FINDINGS:
        if LEVEL_ORDER.index(score_level) < LEVEL_ORDER.index(ESCALATE_TO):
            level = ESCALATE_TO
            escalated = True

    return {
        "category_scores": {cat: round(float(pct), 1) for cat, pct in exact.items()},
        "overall": overall,
        "level": level,
        "score_level": score_level,
        "critical_findings": findings,
        "escalated": escalated,
    }


# ---------------------------------------------------------------------------
# 4. Recommendations (rule 7)
# ---------------------------------------------------------------------------

def recommend(questions, answers, top_n=TOP_N):
    """One recommendation per question not answered Yes.

    Sorted: critical questions first, then highest weight, then question order.
    Returns the top_n as a list of dicts (pass top_n=None for all of them).
    """
    table = answers_table(questions, answers)
    table["order"] = range(len(table))
    todo = table[table["answer"] != "Yes"]
    todo = todo.sort_values(["critical", "weight", "order"], ascending=[False, False, True])
    if top_n is not None:
        todo = todo.head(top_n)

    recs = []
    for rank, row in enumerate(todo.itertuples(), start=1):
        recs.append({
            "rank": rank,
            "question_id": row.question_id,
            "category": row.category,
            "answer": row.answer,
            "weight": int(row.weight),
            "critical": bool(row.critical),
            "recommendation": row.recommendation,
        })
    return recs


def compare_results(old_result, new_result):
    """Compare two scored results category by category (for the Compare screen
    when you have results in memory; database.compare does it from saved data).
    Returns a DataFrame: category, old %, new %, change (negative = less risk)."""
    rows = []
    for cat, old_pct in old_result["category_scores"].items():
        new_pct = new_result["category_scores"].get(cat)
        rows.append({"category": cat, "old %": old_pct, "new %": new_pct,
                     "change": round(new_pct - old_pct, 1)})
    rows.append({"category": "Overall", "old %": old_result["overall"],
                 "new %": new_result["overall"],
                 "change": new_result["overall"] - old_result["overall"]})
    return pd.DataFrame(rows)
