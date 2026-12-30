import json
from db import get_connection


def as_jsonb(data):
    return json.dumps(data)


def parse_time(value):
    return value if value else None


def clear_parsed_tables(cur):
    cur.execute("DELETE FROM meta_profiles;")
    cur.execute("DELETE FROM meta_posts;")
    cur.execute("DELETE FROM meta_comments;")
    cur.execute("DELETE FROM meta_likes;")
    cur.execute("DELETE FROM meta_connections;")
    cur.execute("DELETE FROM meta_messages;")


def insert_profile(cur, platform, data):
    username = data.get("username")
    full_name = data.get("full_name") or data.get("name")
    email = data.get("email")
    phone_number = data.get("phone_number")

    cur.execute(
        """
        INSERT INTO meta_profiles (
            platform, username, full_name, email, phone_number, raw_data
        )
        VALUES (%s, %s, %s, %s, %s, %s::jsonb);
        """,
        (
            platform,
            username,
            full_name,
            email,
            phone_number,
            as_jsonb(data),
        ),
    )


def insert_posts(cur, platform, posts, source_file):
    if not isinstance(posts, list):
        return 0

    count = 0

    for post in posts:
        cur.execute(
            """
            INSERT INTO meta_posts (
                platform, external_id, title, caption, post_type,
                created_time, media_uri, source_file, raw_data
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb);
            """,
            (
                platform,
                post.get("external_id"),
                post.get("title"),
                post.get("caption"),
                post.get("post_type"),
                parse_time(post.get("created_time")),
                post.get("media_uri"),
                source_file,
                as_jsonb(post),
            ),
        )
        count += 1

    return count


def insert_comments(cur, platform, comments, source_file):
    if not isinstance(comments, list):
        return 0

    count = 0

    for comment in comments:
        cur.execute(
            """
            INSERT INTO meta_comments (
                platform, post_external_id, commenter_name,
                comment_text, created_time, source_file, raw_data
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb);
            """,
            (
                platform,
                comment.get("post_external_id"),
                comment.get("commenter_name"),
                comment.get("comment_text"),
                parse_time(comment.get("created_time")),
                source_file,
                as_jsonb(comment),
            ),
        )
        count += 1

    return count


def insert_likes(cur, platform, likes, source_file):
    if not isinstance(likes, list):
        return 0

    count = 0

    for like in likes:
        cur.execute(
            """
            INSERT INTO meta_likes (
                platform, target_type, target_name,
                reaction_type, created_time, source_file, raw_data
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb);
            """,
            (
                platform,
                like.get("target_type"),
                like.get("target_name"),
                like.get("reaction_type"),
                parse_time(like.get("created_time")),
                source_file,
                as_jsonb(like),
            ),
        )
        count += 1

    return count


def insert_connections(cur, platform, data, source_file):
    count = 0

    if platform == "instagram" and isinstance(data, dict):
        for connection_type in ["followers", "following"]:
            people = data.get(connection_type, [])

            for person in people:
                cur.execute(
                    """
                    INSERT INTO meta_connections (
                        platform, connection_type, name, username,
                        profile_url, created_time, source_file, raw_data
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb);
                    """,
                    (
                        platform,
                        connection_type,
                        person.get("name"),
                        person.get("username"),
                        person.get("profile_url"),
                        parse_time(person.get("created_time")),
                        source_file,
                        as_jsonb(person),
                    ),
                )
                count += 1

    elif platform == "facebook" and isinstance(data, list):
        for person in data:
            cur.execute(
                """
                INSERT INTO meta_connections (
                    platform, connection_type, name, username,
                    profile_url, created_time, source_file, raw_data
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb);
                """,
                (
                    platform,
                    "friend",
                    person.get("name"),
                    person.get("username"),
                    person.get("profile_url"),
                    parse_time(person.get("created_time")),
                    source_file,
                    as_jsonb(person),
                ),
            )
            count += 1

    return count


def insert_messages(cur, platform, data, source_file):
    if not isinstance(data, dict):
        return 0

    conversations = data.get("conversations", [])
    count = 0

    for conversation in conversations:
        conversation_name = conversation.get("conversation_name")
        messages = conversation.get("messages", [])

        for message in messages:
            cur.execute(
                """
                INSERT INTO meta_messages (
                    platform, conversation_name, sender_name,
                    message_text, created_time, source_file, raw_data
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb);
                """,
                (
                    platform,
                    conversation_name,
                    message.get("sender_name"),
                    message.get("message_text"),
                    parse_time(message.get("created_time")),
                    source_file,
                    as_jsonb(message),
                ),
            )
            count += 1

    return count


def main():
    conn = get_connection()
    cur = conn.cursor()

    try:
        print("Clearing old parsed data...")
        clear_parsed_tables(cur)

        cur.execute("""
            SELECT platform, file_path, file_name, json_data
            FROM meta_raw_files
            ORDER BY platform, file_path;
        """)

        rows = cur.fetchall()

        counts = {
            "profiles": 0,
            "posts": 0,
            "comments": 0,
            "likes": 0,
            "connections": 0,
            "messages": 0,
        }

        for platform, file_path, file_name, json_data in rows:
            file_path_lower = file_path.lower()

            if "profile" in file_path_lower:
                insert_profile(cur, platform, json_data)
                counts["profiles"] += 1
                print(f"Parsed profile: {file_path}")

            elif "post" in file_path_lower:
                added = insert_posts(cur, platform, json_data, file_path)
                counts["posts"] += added
                print(f"Parsed posts: {file_path} ({added})")

            elif "comment" in file_path_lower:
                added = insert_comments(cur, platform, json_data, file_path)
                counts["comments"] += added
                print(f"Parsed comments: {file_path} ({added})")

            elif "like" in file_path_lower or "reaction" in file_path_lower:
                added = insert_likes(cur, platform, json_data, file_path)
                counts["likes"] += added
                print(f"Parsed likes/reactions: {file_path} ({added})")

            elif "followers" in file_path_lower or "following" in file_path_lower or "friends" in file_path_lower:
                added = insert_connections(cur, platform, json_data, file_path)
                counts["connections"] += added
                print(f"Parsed connections: {file_path} ({added})")

            elif "message" in file_path_lower:
                added = insert_messages(cur, platform, json_data, file_path)
                counts["messages"] += added
                print(f"Parsed messages: {file_path} ({added})")

        conn.commit()

        print("\nParsing complete.")
        for key, value in counts.items():
            print(f"{key}: {value}")

    except Exception as e:
        conn.rollback()
        print("Parsing failed. Rolled back changes.")
        print(e)

    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()