from db import get_connection


TABLES = [
    "meta_raw_files",
    "meta_profiles",
    "meta_posts",
    "meta_comments",
    "meta_likes",
    "meta_connections",
    "meta_messages",
]


def print_table_counts(cur):
    print("\nTable counts:")
    for table in TABLES:
        cur.execute(f"SELECT COUNT(*) FROM {table};")
        count = cur.fetchone()[0]
        print(f"- {table}: {count}")


def print_platform_counts(cur):
    print("\nPlatform-wise parsed counts:")

    parsed_tables = [
        "meta_profiles",
        "meta_posts",
        "meta_comments",
        "meta_likes",
        "meta_connections",
        "meta_messages",
    ]

    for table in parsed_tables:
        cur.execute(f"""
            SELECT platform, COUNT(*)
            FROM {table}
            GROUP BY platform
            ORDER BY platform;
        """)
        rows = cur.fetchall()

        print(f"\n{table}:")
        for platform, count in rows:
            print(f"  {platform}: {count}")


def print_recent_messages(cur):
    print("\nRecent messages:")
    cur.execute("""
        SELECT platform, conversation_name, sender_name, message_text, created_time
        FROM meta_messages
        ORDER BY created_time DESC
        LIMIT 5;
    """)

    for row in cur.fetchall():
        print(row)


def print_recent_posts(cur):
    print("\nRecent posts:")
    cur.execute("""
        SELECT platform, external_id, caption, created_time
        FROM meta_posts
        ORDER BY created_time DESC
        LIMIT 5;
    """)

    for row in cur.fetchall():
        print(row)


def main():
    conn = get_connection()
    cur = conn.cursor()

    print_table_counts(cur)
    print_platform_counts(cur)
    print_recent_posts(cur)
    print_recent_messages(cur)

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()