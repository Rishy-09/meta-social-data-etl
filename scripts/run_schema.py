from pathlib import Path
from db import get_connection

BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMA_FILE = BASE_DIR / "sql" / "schema.sql"

def main():
    sql = SCHEMA_FILE.read_text(encoding="utf-8")

    conn = get_connection()
    cur = conn.cursor()

    print("Running schema.sql...")
    cur.execute(sql)
    conn.commit()

    cur.close()
    conn.close()

    print("Schema created successfully.")

if __name__ == "__main__":
    main()