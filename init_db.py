import sqlite3
from pathlib import Path
DB_PATH = Path('predictions.db')
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    age INTEGER,
    sex INTEGER,
    cp INTEGER,
    trestbps INTEGER,
    chol INTEGER,
    thalach INTEGER,
    BMI REAL,
    smoking INTEGER,
    physical_activity INTEGER,
    risk_score REAL,
    risk_level TEXT
)
''')
conn.commit()
conn.close()
print('Initialized DB at', DB_PATH)
