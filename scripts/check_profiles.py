from db import get_connection


def main():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT platform, username, full_name, email, phone_number
        FROM meta_profiles
        ORDER BY id;
    """)

    rows = cur.fetchall()

    print("Parsed profiles:")
    for row in rows:
        print(row)

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()