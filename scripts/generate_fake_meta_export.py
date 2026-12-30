import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
import random

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "raw_data"

INSTAGRAM_DIR = RAW_DATA_DIR / "instagram"
FACEBOOK_DIR = RAW_DATA_DIR / "facebook"

random.seed(42)


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Created: {path.relative_to(BASE_DIR)}")


def ts(days_ago):
    dt = datetime.now(timezone.utc) - timedelta(days=days_ago)
    return dt.isoformat()


def generate_instagram():
    profile = {
        "username": "naman_ai",
        "full_name": "Naman Chanana",
        "email": "naman@example.com",
        "phone_number": None,
        "bio": "B.Tech CSE AIML student building ML projects."
    }

    posts = [
        {
            "external_id": "ig_post_001",
            "caption": "Built a small ML model today. Training loss finally went down.",
            "post_type": "photo",
            "created_time": ts(20),
            "media_uri": "media/posts/ml_model.jpg"
        },
        {
            "external_id": "ig_post_002",
            "caption": "Working on a Neo4j email similarity graph prototype.",
            "post_type": "carousel",
            "created_time": ts(12),
            "media_uri": "media/posts/neo4j_graph.jpg"
        },
        {
            "external_id": "ig_post_003",
            "caption": "Late night debugging but finally fixed the parser.",
            "post_type": "story",
            "created_time": ts(3),
            "media_uri": "media/stories/debugging.png"
        }
    ]

    comments = [
        {
            "post_external_id": "ig_post_001",
            "commenter_name": "Aman",
            "comment_text": "Bro this looks solid!",
            "created_time": ts(19)
        },
        {
            "post_external_id": "ig_post_002",
            "commenter_name": "Riya",
            "comment_text": "Graph DB project?",
            "created_time": ts(11)
        },
        {
            "post_external_id": "ig_post_003",
            "commenter_name": "Kunal",
            "comment_text": "Parser errors are the worst.",
            "created_time": ts(2)
        }
    ]

    likes = [
        {
            "target_type": "post",
            "target_name": "AI project reel",
            "reaction_type": "like",
            "created_time": ts(15)
        },
        {
            "target_type": "post",
            "target_name": "Neo4j tutorial post",
            "reaction_type": "like",
            "created_time": ts(8)
        }
    ]

    connections = {
        "followers": [
            {
                "name": "Aman Sharma",
                "username": "aman_dev",
                "profile_url": "https://instagram.com/aman_dev",
                "created_time": ts(100)
            },
            {
                "name": "Riya Mehta",
                "username": "riya_codes",
                "profile_url": "https://instagram.com/riya_codes",
                "created_time": ts(80)
            }
        ],
        "following": [
            {
                "name": "OpenAI",
                "username": "openai",
                "profile_url": "https://instagram.com/openai",
                "created_time": ts(200)
            },
            {
                "name": "Neo4j",
                "username": "neo4j",
                "profile_url": "https://instagram.com/neo4j",
                "created_time": ts(120)
            }
        ]
    }

    messages = {
        "conversations": [
            {
                "conversation_name": "Aman Sharma",
                "messages": [
                    {
                        "sender_name": "Naman Chanana",
                        "message_text": "I finished the Supabase schema.",
                        "created_time": ts(2)
                    },
                    {
                        "sender_name": "Aman Sharma",
                        "message_text": "Nice, now parse the JSON files.",
                        "created_time": ts(2)
                    }
                ]
            },
            {
                "conversation_name": "Riya Mehta",
                "messages": [
                    {
                        "sender_name": "Riya Mehta",
                        "message_text": "Are you still working on ML internships?",
                        "created_time": ts(5)
                    },
                    {
                        "sender_name": "Naman Chanana",
                        "message_text": "Yes, building projects for that.",
                        "created_time": ts(5)
                    }
                ]
            }
        ]
    }

    write_json(INSTAGRAM_DIR / "personal_information" / "profile.json", profile)
    write_json(INSTAGRAM_DIR / "your_instagram_activity" / "posts.json", posts)
    write_json(INSTAGRAM_DIR / "your_instagram_activity" / "comments.json", comments)
    write_json(INSTAGRAM_DIR / "your_instagram_activity" / "likes.json", likes)
    write_json(INSTAGRAM_DIR / "connections" / "followers_and_following.json", connections)
    write_json(INSTAGRAM_DIR / "messages" / "inbox" / "messages.json", messages)


def generate_facebook():
    profile = {
        "name": "Naman Chanana",
        "username": "naman.chanana",
        "email": "naman@example.com",
        "phone_number": None,
        "profile_created": "2019-01-01"
    }

    posts = [
        {
            "external_id": "fb_post_001",
            "title": "Project update",
            "caption": "Created PostgreSQL schema for Meta data export parser.",
            "post_type": "status",
            "created_time": ts(10),
            "media_uri": None
        },
        {
            "external_id": "fb_post_002",
            "title": "Learning update",
            "caption": "Started exploring data pipelines and parsers.",
            "post_type": "status",
            "created_time": ts(4),
            "media_uri": None
        }
    ]

    comments = [
        {
            "post_external_id": "fb_post_001",
            "commenter_name": "Rahul",
            "comment_text": "Good progress!",
            "created_time": ts(9)
        },
        {
            "post_external_id": "fb_post_002",
            "commenter_name": "Sneha",
            "comment_text": "This can become a nice portfolio project.",
            "created_time": ts(3)
        }
    ]

    likes = [
        {
            "target_type": "page",
            "target_name": "PostgreSQL",
            "reaction_type": "like",
            "created_time": ts(50)
        },
        {
            "target_type": "page",
            "target_name": "Python Developers",
            "reaction_type": "follow",
            "created_time": ts(70)
        }
    ]

    friends = [
        {
            "name": "Rahul Verma",
            "username": "rahul.verma",
            "profile_url": "https://facebook.com/rahul.verma",
            "created_time": ts(500)
        },
        {
            "name": "Sneha Kapoor",
            "username": "sneha.kapoor",
            "profile_url": "https://facebook.com/sneha.kapoor",
            "created_time": ts(400)
        }
    ]

    messages = {
        "conversations": [
            {
                "conversation_name": "Rahul Verma",
                "messages": [
                    {
                        "sender_name": "Rahul Verma",
                        "message_text": "Did you complete the import script?",
                        "created_time": ts(1)
                    },
                    {
                        "sender_name": "Naman Chanana",
                        "message_text": "Yes, now working on parser scripts.",
                        "created_time": ts(1)
                    }
                ]
            }
        ]
    }

    write_json(FACEBOOK_DIR / "profile_information" / "profile.json", profile)
    write_json(FACEBOOK_DIR / "posts" / "your_posts.json", posts)
    write_json(FACEBOOK_DIR / "comments_and_reactions" / "comments.json", comments)
    write_json(FACEBOOK_DIR / "comments_and_reactions" / "likes_and_reactions.json", likes)
    write_json(FACEBOOK_DIR / "friends_and_followers" / "friends.json", friends)
    write_json(FACEBOOK_DIR / "messages" / "inbox" / "messages.json", messages)


def main():
    generate_instagram()
    generate_facebook()
    print("\nFake Meta export generated successfully.")


if __name__ == "__main__":
    main()