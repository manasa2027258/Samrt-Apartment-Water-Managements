import sqlite3

def create_database():
    conn = sqlite3.connect("water_management.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS survey_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            block TEXT,
            issue TEXT,
            description TEXT,
            date TEXT,
            photo BLOB
        )
    """)

    columns = [
        "pipeline_id",
        "photo"
    ]

    for column in columns:
        try:
            cursor.execute(
                f"ALTER TABLE survey_records ADD COLUMN {column} TEXT"
            )
        except sqlite3.OperationalError:
            pass

    conn.commit()
    conn.close()


def save_survey(block, issue, description, date, photo=None, pipeline_id=None):
    conn = sqlite3.connect("water_management.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO survey_records
        (block, issue, description, date, photo, pipeline_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (block, issue, description, date, photo, pipeline_id))

    conn.commit()
    conn.close()