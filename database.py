import sqlite3
from pathlib import Path
from contextlib import contextmanager
import pandas as pd

DB_PATH = Path(__file__).resolve().parent / 'cybershield.db'


@contextmanager
def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db(path=DB_PATH):
    global DB_PATH
    DB_PATH = Path(path)
    with _connect() as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS assessments (
                assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization TEXT NOT NULL,
                assessor TEXT NOT NULL,
                date TEXT NOT NULL,
                overall_score INTEGER NOT NULL CHECK(overall_score BETWEEN 0 AND 100),
                risk_level TEXT NOT NULL CHECK(risk_level IN ('Low','Moderate','High','Critical')),
                critical_count INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS answers (
                assessment_id INTEGER NOT NULL REFERENCES assessments(assessment_id),
                question_id TEXT NOT NULL,
                answer TEXT NOT NULL CHECK(answer IN ('Yes','Partially','No','Unsure')),
                PRIMARY KEY (assessment_id, question_id)
            );
            CREATE TABLE IF NOT EXISTS category_scores (
                assessment_id INTEGER NOT NULL REFERENCES assessments(assessment_id),
                category TEXT NOT NULL,
                risk_pct REAL NOT NULL CHECK(risk_pct BETWEEN 0 AND 100),
                PRIMARY KEY (assessment_id, category)
            );
        ''')


def save_assessment(org, assessor, date, answers, result):
    if not org.strip():
        raise ValueError('Organization name is required.')
    if len(answers) != 30:
        raise ValueError('Exactly 30 answers are required.')
    scores = result['category_scores']
    if len(scores) != 6:
        raise ValueError('Exactly 6 category scores are required.')
    with _connect() as conn:
        cursor = conn.execute('''INSERT INTO assessments
            (organization, assessor, date, overall_score, risk_level, critical_count)
            VALUES (?, ?, ?, ?, ?, ?)''',
            (org.strip(), assessor, date, result['overall'], result['level'],
             len(result['critical_findings'])))
        assessment_id = cursor.lastrowid
        conn.executemany('INSERT INTO answers VALUES (?, ?, ?)',
                         [(assessment_id, q, a) for q, a in answers.items()])
        conn.executemany('INSERT INTO category_scores VALUES (?, ?, ?)',
                         [(assessment_id, c, float(s)) for c, s in scores.items()])
    return assessment_id


def get_history(org):
    with _connect() as conn:
        return pd.read_sql_query('''SELECT * FROM assessments
            WHERE organization = ? COLLATE NOCASE
            ORDER BY date DESC, assessment_id DESC''', conn, params=(org.strip(),))


def get_assessment(assessment_id):
    with _connect() as conn:
        row = conn.execute('SELECT * FROM assessments WHERE assessment_id = ?',
                           (assessment_id,)).fetchone()
        if row is None:
            return None
        record = dict(row)
        record['answers'] = dict(conn.execute(
            'SELECT question_id, answer FROM answers WHERE assessment_id = ?',
            (assessment_id,)).fetchall())
        record['category_scores'] = dict(conn.execute(
            'SELECT category, risk_pct FROM category_scores WHERE assessment_id = ?',
            (assessment_id,)).fetchall())
        return record


def compare(id_old, id_new):
    old = get_assessment(id_old)
    new = get_assessment(id_new)
    if old is None or new is None:
        raise ValueError('Assessment not found.')
    if old['organization'].casefold() != new['organization'].casefold():
        raise ValueError('Choose assessments from the same organization.')
    rows = []
    for category, old_pct in old['category_scores'].items():
        new_pct = new['category_scores'][category]
        rows.append({'category': category, 'old %': old_pct,
                     'new %': new_pct, 'change': round(new_pct - old_pct, 2)})
    return pd.DataFrame(rows, columns=['category', 'old %', 'new %', 'change'])


if __name__ == '__main__':
    init_db()
    print('CyberShield database created successfully.')
