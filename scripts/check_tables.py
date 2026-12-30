from db import get_connection

def main():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
          AND table_name LIKE 'meta_%'
        ORDER BY table_name;
    """)

    tables = cur.fetchall()

    print("Meta tables found:")
    for table in tables:
        print("-", table[0])

    cur.close()
    conn.close()

if __name__ == "__main__":
    main()