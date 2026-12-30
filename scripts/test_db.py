from db import get_connection

try:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT current_database(), current_user, version();")
    db_name, user_name, version = cur.fetchone()

    print("Connected to Supabase Postgres successfully.")
    print("Database:", db_name)
    print("User:", user_name)
    print("Version:", version)

    cur.close()
    conn.close()

except Exception as e:
    print("Database connection failed:")
    print(e)