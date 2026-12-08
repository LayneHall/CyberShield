"""CyberShield report export. Owner: Layne.

Writes one assessment to a CSV file that opens cleanly in Excel or Google Sheets.
Layout is "long" format: every row is section, item, value, detail. That keeps it
a single simple table even though it holds a summary, 6 categories and the recs.

Standard library only (csv, os, datetime).
"""

import csv
import os
import re
from datetime import date as _date

DISCLAIMER = "Educational model only. Not an official security audit or certification."


def default_report_path(org, date=None, folder="reports"):
    """reports/Riverside_Dental_2026-11-01.csv (unsafe filename characters removed)."""
    safe_org = re.sub(r"[^A-Za-z0-9]+", "_", org).strip("_") or "assessment"
    return os.path.join(folder, f"{safe_org}_{date or _date.today().isoformat()}.csv")


def export_report(org, result, recs, path, date=None, assessor=None):
    """Write the report CSV and return the path it was written to.

    org, date, assessor  -> text for the header rows
    result               -> dict from scoring.score_assessment
    recs                 -> list from scoring.recommend
    path                 -> where to save it; folders are created if needed

    Raises ValueError with a readable message if the file can't be written
    (for example it is open in Excel on Windows), so the GUI can show it.
    """
    rows = [
        ("Summary", "Organization", org, ""),
        ("Summary", "Assessor", assessor or "", ""),
        ("Summary", "Date", date or "", ""),
        ("Summary", "Overall risk score", result["overall"], "0 = lowest risk, 100 = highest"),
        ("Summary", "Risk level", result["level"],
         f"Raised from {result['score_level']} because of "
         f"{len(result['critical_findings'])} critical findings" if result["escalated"] else ""),
        ("Summary", "Critical findings", len(result["critical_findings"]),
         ", ".join(result["critical_findings"])),
    ]
    for category, pct in result["category_scores"].items():
        rows.append(("Category risk %", category, pct, ""))
    if recs:
        for rec in recs:
            tag = "CRITICAL" if rec["critical"] else f"weight {rec['weight']}"
            rows.append((f"Recommendation {rec['rank']}", rec["question_id"], rec["recommendation"],
                         f"{rec['category']}; answered {rec['answer']}; {tag}"))
    else:
        rows.append(("Recommendation", "-", "No recommendations. Every question was answered Yes.", ""))
    rows.append(("Note", "Disclaimer", DISCLAIMER, ""))

    folder = os.path.dirname(path)
    try:
        if folder:
            os.makedirs(folder, exist_ok=True)
        # utf-8-sig so Excel shows any special characters correctly
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["section", "item", "value", "detail"])
            writer.writerows(rows)
    except OSError as e:
        raise ValueError(f"Could not save the report to {path}. Is it open in another program? ({e})")
    return path
