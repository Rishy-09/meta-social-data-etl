from pathlib import Path
from db import get_connection

BASE_DIR = Path(__file__).resolve().parent.parent
MIGRATION_FILE = BASE_DIR / "sql" / "add_raw_file_unique_constraint.sql"

def main():
    sql = MIGRATION_FILE.read_text(encoding="utf-8")

    conn = get_connection()
    cur = conn.cursor()

    try:
        print("Running migration...")
        cur.execute(sql)
        conn.commit()
        print("Migration completed successfully.")

    except Exception as e:
        conn.rollback()
        print("Migration failed:")
        print(e)

    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    main()