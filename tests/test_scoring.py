"""Automated tests for scoring.py and report.py (PLAN.md section 5, T1-T5 and T9,
plus extra problem cases). Standard library unittest.

Run from the CyberShield folder:
    python -m unittest -v
"""

import csv
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import scoring  # noqa: E402
import report   # noqa: E402

QUESTIONS = scoring.load_questions(os.path.join(ROOT, "data", "questions.csv"))
SAMPLES = os.path.join(ROOT, "sample_data")


def load(name):
    info = scoring.load_answer_file(os.path.join(SAMPLES, name))
    assert info["problems"] == [], info["problems"]
    return info


def run(name):
    info = load(name)
    return (scoring.score_assessment(QUESTIONS, info["answers"]),
            scoring.recommend(QUESTIONS, info["answers"]))


def rounded(result):
    """Category scores as whole numbers, matching the PLAN.md table."""
    return {cat: scoring.round_half_up(p) for cat, p in result["category_scores"].items()}


class TestQuestionBank(unittest.TestCase):
    def test_loads_30_questions_6_categories_6_critical(self):
        self.assertEqual(len(QUESTIONS), 30)
        self.assertEqual(QUESTIONS["category"].nunique(), 6)
        self.assertEqual(int(QUESTIONS["critical"].sum()), 6)

    def test_missing_question_file_gives_clear_error(self):
        with self.assertRaisesRegex(ValueError, "not found"):
            scoring.load_questions("no_such_file.csv")


class TestNormalUse(unittest.TestCase):
    def test_T1_secure_org(self):
        result, recs = run("secure_org.csv")
        self.assertEqual(result["overall"], 0)
        self.assertEqual(result["level"], "Low")
        self.assertEqual(result["critical_findings"], [])
        self.assertFalse(result["escalated"])
        self.assertEqual(recs, [])
        self.assertTrue(all(p == 0 for p in result["category_scores"].values()))

    def test_T2_vulnerable_org_v1(self):
        result, recs = run("vulnerable_org_v1.csv")
        self.assertEqual(result["overall"], 55)
        self.assertEqual(result["level"], "High")
        self.assertFalse(result["escalated"])  # already High from the score
        self.assertEqual(rounded(result), {
            "Password security": 72, "Network security": 40, "Data protection": 78,
            "Access control": 30, "Software updates": 38, "Employee awareness": 75})
        self.assertEqual(result["critical_findings"], ["PW1", "DP1", "EA1"])
        self.assertEqual([r["question_id"] for r in recs], ["PW1", "DP1", "EA1", "PW2", "PW4"])


class TestDifferentScenarios(unittest.TestCase):
    def test_T3_improvement_over_time(self):
        old, _ = run("vulnerable_org_v1.csv")
        new, _ = run("vulnerable_org_v2.csv")
        self.assertEqual(new["overall"], 34)
        self.assertEqual(new["level"], "Moderate")
        self.assertEqual(new["critical_findings"], [])
        diff = scoring.compare_results(old, new).set_index("category")
        self.assertEqual(scoring.round_half_up(diff.loc["Password security", "new %"]), 28)
        self.assertEqual(scoring.round_half_up(diff.loc["Data protection", "new %"]), 33)
        self.assertEqual(scoring.round_half_up(diff.loc["Employee awareness", "new %"]), 38)
        for cat in ["Network security", "Access control", "Software updates"]:
            self.assertEqual(diff.loc[cat, "change"], 0)
        self.assertEqual(diff.loc["Overall", "change"], -21)

    def test_T4_escalation_rule(self):
        result, recs = run("two_critical_gaps.csv")
        self.assertEqual(result["overall"], 11)
        self.assertEqual(result["score_level"], "Low")
        self.assertEqual(result["level"], "High")
        self.assertTrue(result["escalated"])
        self.assertEqual(result["critical_findings"], ["PW1", "DP1"])
        self.assertEqual([r["question_id"] for r in recs], ["PW1", "DP1"])

    def test_one_critical_finding_does_not_escalate(self):
        answers = {q: "Yes" for q in QUESTIONS["question_id"]}
        answers["PW1"] = "No"
        result = scoring.score_assessment(QUESTIONS, answers)
        self.assertEqual(result["level"], "Low")
        self.assertFalse(result["escalated"])

    def test_escalation_never_lowers_a_critical_level(self):
        answers = {q: "No" for q in QUESTIONS["question_id"]}
        result = scoring.score_assessment(QUESTIONS, answers)
        self.assertEqual(result["overall"], 100)
        self.assertEqual(result["level"], "Critical")
        self.assertFalse(result["escalated"])

    def test_partially_on_critical_question_is_not_a_finding(self):
        answers = {q: "Yes" for q in QUESTIONS["question_id"]}
        answers["PW1"] = "Partially"
        answers["DP1"] = "Partially"
        result = scoring.score_assessment(QUESTIONS, answers)
        self.assertEqual(result["critical_findings"], [])

    def test_answers_are_case_and_space_insensitive(self):
        answers = {q: " yes " for q in QUESTIONS["question_id"]}
        self.assertEqual(scoring.validate_answers(QUESTIONS, answers), [])
        self.assertEqual(scoring.score_assessment(QUESTIONS, answers)["overall"], 0)

    def test_level_cutoffs(self):
        self.assertEqual(scoring.level_for_score(24), "Low")
        self.assertEqual(scoring.level_for_score(25), "Moderate")
        self.assertEqual(scoring.level_for_score(50), "High")
        self.assertEqual(scoring.level_for_score(75), "Critical")


class TestProblemCases(unittest.TestCase):
    def test_T5_bad_input_file(self):
        info = load("bad_input.csv")
        problems = scoring.validate_answers(QUESTIONS, info["answers"])
        self.assertEqual(len(problems), 3)
        text = " ".join(problems)
        self.assertIn("AC3", text)
        self.assertIn("SU2", text)
        self.assertIn('NW2 has invalid answer "Maybe"', text)
        with self.assertRaises(ValueError):  # refuses to score, so nothing gets saved
            scoring.score_assessment(QUESTIONS, info["answers"])

    def test_T6_blank_answer_is_named(self):
        answers = {q: "Yes" for q in QUESTIONS["question_id"]}
        answers["PW3"] = ""
        self.assertEqual(scoring.validate_answers(QUESTIONS, answers),
                         ["PW3 has not been answered."])

    def test_T7_blank_organization_refused(self):
        problems = scoring.validate_info("  ", "Sample User", "2026-12-01")
        self.assertEqual(problems, ["Organization name is required."])

    def test_bad_date_refused(self):
        problems = scoring.validate_info("Org", "Me", "12/01/2026")
        self.assertEqual(len(problems), 1)
        self.assertIn("YYYY-MM-DD", problems[0])

    def test_unknown_question_id(self):
        answers = {q: "Yes" for q in QUESTIONS["question_id"]}
        answers["ZZ9"] = "Yes"
        self.assertEqual(scoring.validate_answers(QUESTIONS, answers), ["Unknown question ID ZZ9."])

    def test_missing_answer_file(self):
        info = scoring.load_answer_file("no_such_file.csv")
        self.assertIn("File not found", info["problems"][0])

    def test_wrong_columns_and_mixed_orgs(self):
        with tempfile.TemporaryDirectory() as tmp:
            p1 = os.path.join(tmp, "cols.csv")
            with open(p1, "w") as f:
                f.write("org,question,answer\nA,PW1,Yes\n")
            self.assertIn("Missing column", scoring.load_answer_file(p1)["problems"][0])

            p2 = os.path.join(tmp, "mixed.csv")
            with open(p2, "w") as f:
                f.write("organization,assessor,date,question_id,answer\n"
                        "A,Me,2026-12-01,PW1,Yes\nB,Me,2026-12-01,PW2,Yes\n")
            self.assertIn("More than one organization", scoring.load_answer_file(p2)["problems"][0])

    def test_empty_answer_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "empty.csv")
            open(p, "w").close()
            self.assertEqual(scoring.load_answer_file(p)["problems"], ["The file is empty."])


class TestReport(unittest.TestCase):
    def test_T9_export_report(self):
        info = load("vulnerable_org_v1.csv")
        result = scoring.score_assessment(QUESTIONS, info["answers"])
        recs = scoring.recommend(QUESTIONS, info["answers"])
        with tempfile.TemporaryDirectory() as tmp:
            path = report.default_report_path(info["organization"], info["date"],
                                              folder=os.path.join(tmp, "reports"))
            report.export_report(info["organization"], result, recs, path,
                                 date=info["date"], assessor=info["assessor"])
            self.assertTrue(path.endswith("Riverside_Dental_2026-11-01.csv"))
            with open(path, encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
        by_item = {r["item"]: r["value"] for r in rows if r["section"] == "Summary"}
        self.assertEqual(by_item["Organization"], "Riverside Dental")
        self.assertEqual(by_item["Date"], "2026-11-01")
        self.assertEqual(by_item["Overall risk score"], "55")
        self.assertEqual(by_item["Risk level"], "High")
        self.assertEqual(sum(r["section"] == "Category risk %" for r in rows), 6)
        self.assertEqual(sum(r["section"].startswith("Recommendation ") for r in rows), 5)

    def test_report_mentions_escalation(self):
        info = load("two_critical_gaps.csv")
        result = scoring.score_assessment(QUESTIONS, info["answers"])
        with tempfile.TemporaryDirectory() as tmp:
            path = report.export_report("Lakeside", result, [], os.path.join(tmp, "r.csv"))
            with open(path, encoding="utf-8-sig") as f:
                text = f.read()
        self.assertIn("Raised from Low", text)


if __name__ == "__main__":
    unittest.main()
