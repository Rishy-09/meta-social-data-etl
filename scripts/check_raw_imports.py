from db import get_connection

def main():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT platform, file_path, file_name, imported_at
        FROM meta_raw_files
        ORDER BY id;
    """)

    rows = cur.fetchall()

    print("Raw files imported:")
    for row in rows:
        print(row)

    cur.close()
    conn.close()

if __name__ == "__main__":
    main()