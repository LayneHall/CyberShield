"""Tests for database.py and dashboard.py, using Layne's scoring module and the
agreed sample data (PLAN.md T8 persistence, plus history/compare problem cases).
Adapted from Joshua's draft database test. Standard library unittest.

Run from the CyberShield folder:
    python -m unittest -v
"""

import os
import sqlite3
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import scoring   # noqa: E402
import database  # noqa: E402
import report    # noqa: E402

QUESTIONS = scoring.load_questions(os.path.join(ROOT, "data", "questions.csv"))
SAMPLES = os.path.join(ROOT, "sample_data")


def answers_from(name):
    info = scoring.load_answer_file(os.path.join(SAMPLES, name))
    assert info["problems"] == [], info["problems"]
    return info["answers"]


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "test.db")
        database.init_db(self.db_path)

    def tearDown(self):
        self.tmp.cleanup()

    def save(self, name, day, org="Riverside Dental"):
        answers = answers_from(name)
        result = scoring.score_assessment(QUESTIONS, answers)
        return database.save_assessment(org, "Sample User", day, answers, result), result

    def test_save_and_reload_after_restart(self):
        """T8: a saved assessment is still there after the database is reopened."""
        aid, result = self.save("vulnerable_org_v1.csv", "2026-11-01")
        database.init_db(self.db_path)  # simulate closing and reopening the app
        record = database.get_assessment(aid)
        self.assertEqual(record["overall_score"], result["overall"])
        self.assertEqual(record["risk_level"], result["level"])
        self.assertEqual(len(record["answers"]), 30)
        self.assertEqual(record["category_scores"], result["category_scores"])

    def test_history_and_compare(self):
        """Different scenario: two assessments for one org, compared over time."""
        old_id, old = self.save("vulnerable_org_v1.csv", "2026-11-01")
        new_id, new = self.save("vulnerable_org_v2.csv", "2026-12-01")
        history = database.get_history("riverside dental")  # search ignores case
        self.assertEqual(list(history["assessment_id"]), [new_id, old_id])  # newest first
        table = database.compare(old_id, new_id)
        self.assertEqual(len(table), 6)
        self.assertTrue((table["change"] <= 0).all())  # every category got safer

    def test_problem_cases(self):
        """Problem cases: blank org, bad answer, unknown id, other org, empty history."""
        answers = answers_from("secure_org.csv")
        result = scoring.score_assessment(QUESTIONS, answers)
        with self.assertRaises(ValueError):
            database.save_assessment("   ", "Sample User", "2026-12-01", answers, result)
        bad = dict(answers, NW2="Maybe")
        with self.assertRaises(sqlite3.IntegrityError):
            database.save_assessment("Riverside Dental", "Sample User", "2026-12-01", bad, result)
        self.assertTrue(database.get_history("Riverside Dental").empty)  # bad save rolled back
        self.assertIsNone(database.get_assessment(999))
        a, _ = self.save("secure_org.csv", "2026-12-01", org="Corner Hardware")
        b, _ = self.save("vulnerable_org_v1.csv", "2026-11-01")
        with self.assertRaises(ValueError):
            database.compare(a, b)

    def test_export_with_date(self):
        """T9 via the app's call: the report shows the assessment date."""
        answers = answers_from("vulnerable_org_v1.csv")
        result = scoring.score_assessment(QUESTIONS, answers)
        path = os.path.join(self.tmp.name, "report.csv")
        report.export_report("Riverside Dental", result, scoring.recommend(QUESTIONS, answers),
                             path, date="2026-11-01")
        with open(path, encoding="utf-8-sig") as f:
            self.assertIn("Summary,Date,2026-11-01", f.read())


class TestDashboard(unittest.TestCase):
    def test_chart_png_is_saved(self):
        try:
            import dashboard
        except ImportError:
            self.skipTest("seaborn not installed")
        result = scoring.score_assessment(QUESTIONS, answers_from("vulnerable_org_v1.csv"))
        with tempfile.TemporaryDirectory() as d:
            path = dashboard.save_chart(result["category_scores"], os.path.join(d, "chart.png"))
            with open(path, "rb") as f:
                self.assertEqual(f.read(8), b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
