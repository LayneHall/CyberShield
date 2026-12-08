"""Score one answer file from the command line, without the GUI.

Useful for testing and screenshots:
    python score_file.py sample_data/vulnerable_org_v1.csv
    python score_file.py sample_data/vulnerable_org_v1.csv --export

Uses only scoring.py and report.py, so it works before the GUI is wired up.
"""

import sys

import report
import scoring


def main(argv):
    if len(argv) < 2:
        print("Usage: python score_file.py <answer_file.csv> [--export]")
        return 1

    questions = scoring.load_questions("data/questions.csv")
    info = scoring.load_answer_file(argv[1])
    problems = info["problems"] + scoring.validate_answers(questions, info["answers"])
    if problems:
        print(f"Could not score {argv[1]}. Nothing was saved. Problems found:")
        for p in problems:
            print("  -", p)
        return 1

    result = scoring.score_assessment(questions, info["answers"])
    recs = scoring.recommend(questions, info["answers"])

    print(f"{info['organization']} ({info['date']})")
    print(f"Overall risk score: {result['overall']}  Level: {result['level']}")
    if result["escalated"]:
        print(f"  Raised from {result['score_level']} because of "
              f"{len(result['critical_findings'])} critical findings.")
    print("Critical findings:", ", ".join(result["critical_findings"]) or "none")
    print("Category risk %:")
    for cat, pct in result["category_scores"].items():
        print(f"  {cat:<20} {pct:5.1f}")
    print("Top recommendations:")
    for r in recs:
        flag = " [CRITICAL]" if r["critical"] else ""
        print(f"  {r['rank']}. {r['question_id']}: {r['recommendation']}{flag}")
    if not recs:
        print("  None. Every question was answered Yes.")

    if "--export" in argv:
        path = report.default_report_path(info["organization"], info["date"])
        report.export_report(info["organization"], result, recs, path,
                             date=info["date"], assessor=info["assessor"])
        print("Report saved to", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
