# Raw test output (run 2026-12-13, Python 3.13.18, pandas 3.0.5, seaborn 0.13.2)

```
$ python -m unittest -v
test_chart_png_is_saved (tests.test_database.TestDashboard.test_chart_png_is_saved) ... ok
test_export_with_date (tests.test_database.TestDatabase.test_export_with_date)
T9 via the app's call: the report shows the assessment date. ... ok
test_history_and_compare (tests.test_database.TestDatabase.test_history_and_compare)
Different scenario: two assessments for one org, compared over time. ... ok
test_problem_cases (tests.test_database.TestDatabase.test_problem_cases)
Problem cases: blank org, bad answer, unknown id, other org, empty history. ... ok
test_save_and_reload_after_restart (tests.test_database.TestDatabase.test_save_and_reload_after_restart)
T8: a saved assessment is still there after the database is reopened. ... ok
test_T3_improvement_over_time (tests.test_scoring.TestDifferentScenarios.test_T3_improvement_over_time) ... ok
test_T4_escalation_rule (tests.test_scoring.TestDifferentScenarios.test_T4_escalation_rule) ... ok
test_answers_are_case_and_space_insensitive (tests.test_scoring.TestDifferentScenarios.test_answers_are_case_and_space_insensitive) ... ok
test_escalation_never_lowers_a_critical_level (tests.test_scoring.TestDifferentScenarios.test_escalation_never_lowers_a_critical_level) ... ok
test_level_cutoffs (tests.test_scoring.TestDifferentScenarios.test_level_cutoffs) ... ok
test_one_critical_finding_does_not_escalate (tests.test_scoring.TestDifferentScenarios.test_one_critical_finding_does_not_escalate) ... ok
test_partially_on_critical_question_is_not_a_finding (tests.test_scoring.TestDifferentScenarios.test_partially_on_critical_question_is_not_a_finding) ... ok
test_T1_secure_org (tests.test_scoring.TestNormalUse.test_T1_secure_org) ... ok
test_T2_vulnerable_org_v1 (tests.test_scoring.TestNormalUse.test_T2_vulnerable_org_v1) ... ok
test_T5_bad_input_file (tests.test_scoring.TestProblemCases.test_T5_bad_input_file) ... ok
test_T6_blank_answer_is_named (tests.test_scoring.TestProblemCases.test_T6_blank_answer_is_named) ... ok
test_T7_blank_organization_refused (tests.test_scoring.TestProblemCases.test_T7_blank_organization_refused) ... ok
test_bad_date_refused (tests.test_scoring.TestProblemCases.test_bad_date_refused) ... ok
test_empty_answer_file (tests.test_scoring.TestProblemCases.test_empty_answer_file) ... ok
test_missing_answer_file (tests.test_scoring.TestProblemCases.test_missing_answer_file) ... ok
test_unknown_question_id (tests.test_scoring.TestProblemCases.test_unknown_question_id) ... ok
test_wrong_columns_and_mixed_orgs (tests.test_scoring.TestProblemCases.test_wrong_columns_and_mixed_orgs) ... ok
test_loads_30_questions_6_categories_6_critical (tests.test_scoring.TestQuestionBank.test_loads_30_questions_6_categories_6_critical) ... ok
test_missing_question_file_gives_clear_error (tests.test_scoring.TestQuestionBank.test_missing_question_file_gives_clear_error) ... ok
test_T9_export_report (tests.test_scoring.TestReport.test_T9_export_report) ... ok
test_report_mentions_escalation (tests.test_scoring.TestReport.test_report_mentions_escalation) ... ok

----------------------------------------------------------------------
Ran 26 tests in 0.707s

OK

$ python score_file.py sample_data/secure_org.csv
Maple Street Bakery (2026-12-01)
Overall risk score: 0  Level: Low
Critical findings: none
Category risk %:
  Password security      0.0
  Network security       0.0
  Data protection        0.0
  Access control         0.0
  Software updates       0.0
  Employee awareness     0.0
Top recommendations:
  None. Every question was answered Yes.

$ python score_file.py sample_data/vulnerable_org_v1.csv
Riverside Dental (2026-11-01)
Overall risk score: 55  Level: High
Critical findings: PW1, DP1, EA1
Category risk %:
  Password security     72.2
  Network security      40.0
  Data protection       77.8
  Access control        30.0
  Software updates      37.5
  Employee awareness    75.0
Top recommendations:
  1. PW1: Turn on MFA for all email and admin accounts. [CRITICAL]
  2. DP1: Set up automatic backups and keep one copy offline. [CRITICAL]
  3. EA1: Run short security training for all staff at least once a year. [CRITICAL]
  4. PW2: Set a minimum password length of 12 characters.
  5. PW4: Change default passwords on routers and devices before use.

$ python score_file.py sample_data/vulnerable_org_v2.csv
Riverside Dental (2026-12-01)
Overall risk score: 34  Level: Moderate
Critical findings: none
Category risk %:
  Password security     27.8
  Network security      40.0
  Data protection       33.3
  Access control        30.0
  Software updates      37.5
  Employee awareness    37.5
Top recommendations:
  1. PW2: Set a minimum password length of 12 characters.
  2. PW4: Change default passwords on routers and devices before use.
  3. NW2: Switch your Wi-Fi to WPA2 or WPA3 with a strong passphrase.
  4. NW4: Require a VPN for remote access to company systems.
  5. NW5: Install endpoint protection on every work computer.

$ python score_file.py sample_data/two_critical_gaps.csv
Lakeside Law Office (2026-12-01)
Overall risk score: 11  Level: High
  Raised from Low because of 2 critical findings.
Critical findings: PW1, DP1
Category risk %:
  Password security     33.3
  Network security       0.0
  Data protection       33.3
  Access control         0.0
  Software updates       0.0
  Employee awareness     0.0
Top recommendations:
  1. PW1: Turn on MFA for all email and admin accounts. [CRITICAL]
  2. DP1: Set up automatic backups and keep one copy offline. [CRITICAL]

$ python score_file.py sample_data/bad_input.csv
Could not score sample_data/bad_input.csv. Nothing was saved. Problems found:
  - NW2 has invalid answer "Maybe" (must be Yes, Partially, No, Unsure).
  - Missing answer for AC3.
  - Missing answer for SU2.

```
