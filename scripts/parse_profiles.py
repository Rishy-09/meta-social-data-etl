import json
from db import get_connection


def parse_instagram_profile(json_data):
    """
    Extract useful Instagram profile fields.
    Works for our sample now.
    Later we will adjust for real Instagram export structure.
    """
    return {
        "username": json_data.get("username"),
        "full_name": json_data.get("full_name"),
        "email": json_data.get("email"),
        "phone_number": json_data.get("phone_number"),
    }


def parse_facebook_profile(json_data):
    """
    Extract useful Facebook profile fields.
    Works for our sample now.
    Later we will adjust for real Facebook export structure.
    """
    return {
        "username": json_data.get("username"),
        "full_name": json_data.get("name") or json_data.get("full_name"),
        "email": json_data.get("email"),
        "phone_number": json_data.get("phone_number"),
    }


def main():
    conn = get_connection()
    cur = conn.cursor()

    # Clear parsed profile table before re-parsing
    cur.execute("DELETE FROM meta_profiles;")

    cur.execute("""
        SELECT platform, file_path, json_data
        FROM meta_raw_files
        WHERE file_name ILIKE '%profile%';
    """)

    rows = cur.fetchall()

    inserted = 0

    for platform, file_path, json_data in rows:
        if platform == "instagram":
            profile = parse_instagram_profile(json_data)
        elif platform == "facebook":
            profile = parse_facebook_profile(json_data)
        else:
            continue

        cur.execute(
            """
            INSERT INTO meta_profiles (
                platform,
                username,
                full_name,
                email,
                phone_number,
                raw_data
            )
            VALUES (%s, %s, %s, %s, %s, %s::jsonb);
            """,
            (
                platform,
                profile.get("username"),
                profile.get("full_name"),
                profile.get("email"),
                profile.get("phone_number"),
                json.dumps(json_data),
            ),
        )

        print(f"Parsed profile from: {file_path}")
        inserted += 1

    conn.commit()

    cur.close()
    conn.close()

    print(f"\nDone. Inserted {inserted} profile rows.")


if __name__ == "__main__":
    main()