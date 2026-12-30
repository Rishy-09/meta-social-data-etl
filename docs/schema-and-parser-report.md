# 📦 Meta Data Parser — Schema & Parser Report

> **Project:** Meta Data Parser

> **Author:** Naman Chanana

> **Date:** June 19, 2026

> **Stack:** Python 3.10+ · PostgreSQL 17 (Supabase) · psycopg2 · python-dotenv

---

> [!IMPORTANT]
> **Disclaimer — Synthetic Data**
> The dataset used throughout this project is **entirely fake/synthetic**, generated programmatically by `generate_fake_meta_export.py`. My real Meta data export has not arrived yet, and I have not ever used Facebook or Instagram. The synthetic data was created solely to validate the schema design and parser logic end-to-end. Once a real export is available, the pipeline is designed to ingest it without any code changes.

---

## 1. Project Overview

**Meta Data Parser** is a Python-based ETL pipeline that:

1. **Ingests** raw JSON data exports from Meta platforms (Instagram & Facebook) into a PostgreSQL database.
2. **Parses** structured fields from those raw files into clean, normalized, queryable tables.
3. **Reports** on the parsed data with table counts, platform breakdowns, and recent record samples.

The pipeline is designed to work with the official "Download Your Information" export that Meta provides (Settings → Your Information → Download Your Information), which produces nested folders of JSON files covering profiles, posts, comments, likes/reactions, connections (followers/following/friends), and messages.

---

## 2. Architecture & Data Flow

```
 ┌─────────────────────────────┐
 │  Meta "Download Your Info"  │
 │  (Instagram / Facebook)     │
 │  → nested JSON files        │
 └──────────┬──────────────────┘
            │  Drop into raw_data/instagram/ and raw_data/facebook/
            ▼
 ┌─────────────────────────────┐
 │  generate_fake_meta_export  │  ← (Optional) Creates synthetic data
 │  .py                        │     if real export is unavailable
 └──────────┬──────────────────┘
            │
            ▼
 ┌─────────────────────────────┐
 │  import_raw_json.py         │  ← Recursively scans raw_data/,
 │                             │     loads each .json file, inserts
 │                             │     into meta_raw_files as JSONB
 └──────────┬──────────────────┘
            │  Upsert on (platform, file_path)
            ▼
 ┌─────────────────────────────┐
 │  Supabase PostgreSQL 17     │
 │  ┌───────────────────────┐  │
 │  │   meta_raw_files      │  │  ← Lossless raw storage
 │  └───────────┬───────────┘  │
 │              │              │
 │              ▼              │
 │  ┌───────────────────────┐  │
 │  │    parse_all.py       │  │  ← Routes by file_path keywords
 │  │                       │  │
 │  │  "profile" → profiles │  │
 │  │  "post"    → posts    │  │
 │  │  "comment" → comments │  │
 │  │  "like"    → likes    │  │
 │  │  "follow"  → connect. │  │
 │  │  "message" → messages │  │
 │  └───────────┬───────────┘  │
 │              │              │
 │              ▼              │
 │  ┌─────────────────────┐   │
 │  │  6 parsed tables:   │   │
 │  │  meta_profiles      │   │
 │  │  meta_posts         │   │
 │  │  meta_comments      │   │
 │  │  meta_likes         │   │
 │  │  meta_connections   │   │
 │  │  meta_messages      │   │
 │  └─────────────────────┘   │
 └──────────┬──────────────────┘
            │
            ▼
 ┌─────────────────────────────┐
 │  final_summary.py           │  ← Generates counts, breakdowns,
 │                             │     and recent record samples
 └─────────────────────────────┘
```

---

## 3. PostgreSQL Schema

### 3.1 Table Overview

The schema defines **7 tables** across two logical tiers:

| #   | Table              | Tier            | Purpose                                                     |
| --- | ------------------ | --------------- | ----------------------------------------------------------- |
| 1   | `meta_raw_files`   | **Raw Storage** | Every original JSON file stored as JSONB — lossless archive |
| 2   | `meta_profiles`    | **Parsed**      | Account/profile information (username, name, email, phone)  |
| 3   | `meta_posts`       | **Parsed**      | Posts with captions, media URIs, timestamps, post type      |
| 4   | `meta_comments`    | **Parsed**      | Comments on posts with commenter name and text              |
| 5   | `meta_likes`       | **Parsed**      | Likes and reactions with target type and reaction type      |
| 6   | `meta_connections` | **Parsed**      | Followers, following, friends with profile URLs             |
| 7   | `meta_messages`    | **Parsed**      | Direct messages with conversation context                   |

### 3.2 Full Schema DDL

```sql
-- ═══════════════════════════════════════════════════════
-- TABLE 1: meta_raw_files — Lossless raw JSON storage
-- ═══════════════════════════════════════════════════════
CREATE TABLE meta_raw_files (
    id            BIGSERIAL    PRIMARY KEY,
    platform      TEXT         NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    file_path     TEXT         NOT NULL,
    file_name     TEXT         NOT NULL,
    json_data     JSONB        NOT NULL,
    imported_at   TIMESTAMPTZ  DEFAULT NOW()
);

-- Migration: prevents duplicate imports on re-run
ALTER TABLE meta_raw_files
ADD CONSTRAINT unique_platform_file_path
UNIQUE (platform, file_path);


-- ═══════════════════════════════════════════════════════
-- TABLE 2: meta_profiles — Parsed profile/account info
-- ═══════════════════════════════════════════════════════
CREATE TABLE meta_profiles (
    id            BIGSERIAL    PRIMARY KEY,
    platform      TEXT         NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    username      TEXT,
    full_name     TEXT,
    email         TEXT,
    phone_number  TEXT,
    raw_data      JSONB,
    created_at    TIMESTAMPTZ  DEFAULT NOW()
);


-- ═══════════════════════════════════════════════════════
-- TABLE 3: meta_posts — Posts with media and timestamps
-- ═══════════════════════════════════════════════════════
CREATE TABLE meta_posts (
    id            BIGSERIAL    PRIMARY KEY,
    platform      TEXT         NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    external_id   TEXT,
    title         TEXT,
    caption       TEXT,
    post_type     TEXT,
    created_time  TIMESTAMPTZ,
    media_uri     TEXT,
    source_file   TEXT,
    raw_data      JSONB
);


-- ═══════════════════════════════════════════════════════
-- TABLE 4: meta_comments — Comments on posts
-- ═══════════════════════════════════════════════════════
CREATE TABLE meta_comments (
    id               BIGSERIAL    PRIMARY KEY,
    platform         TEXT         NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    post_external_id TEXT,
    commenter_name   TEXT,
    comment_text     TEXT,
    created_time     TIMESTAMPTZ,
    source_file      TEXT,
    raw_data         JSONB
);


-- ═══════════════════════════════════════════════════════
-- TABLE 5: meta_likes — Likes and reactions
-- ═══════════════════════════════════════════════════════
CREATE TABLE meta_likes (
    id             BIGSERIAL    PRIMARY KEY,
    platform       TEXT         NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    target_type    TEXT,
    target_name    TEXT,
    reaction_type  TEXT,
    created_time   TIMESTAMPTZ,
    source_file    TEXT,
    raw_data       JSONB
);


-- ═══════════════════════════════════════════════════════
-- TABLE 6: meta_connections — Followers / following / friends
-- ═══════════════════════════════════════════════════════
CREATE TABLE meta_connections (
    id              BIGSERIAL    PRIMARY KEY,
    platform        TEXT         NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    connection_type TEXT         NOT NULL,
    name            TEXT,
    username        TEXT,
    profile_url     TEXT,
    created_time    TIMESTAMPTZ,
    source_file     TEXT,
    raw_data        JSONB
);


-- ═══════════════════════════════════════════════════════
-- TABLE 7: meta_messages — Direct messages
-- ═══════════════════════════════════════════════════════
CREATE TABLE meta_messages (
    id                BIGSERIAL    PRIMARY KEY,
    platform          TEXT         NOT NULL CHECK (platform IN ('instagram', 'facebook')),
    conversation_name TEXT,
    sender_name       TEXT,
    message_text      TEXT,
    created_time      TIMESTAMPTZ,
    source_file       TEXT,
    raw_data          JSONB
);
```

### 3.3 Indexes

```sql
-- Raw files: platform filter + GIN for JSONB querying
CREATE INDEX idx_raw_files_platform    ON meta_raw_files(platform);
CREATE INDEX idx_raw_files_json        ON meta_raw_files USING GIN(json_data);

-- Posts: platform + chronological queries
CREATE INDEX idx_posts_platform        ON meta_posts(platform);
CREATE INDEX idx_posts_created_time    ON meta_posts(created_time);

-- Comments: platform + chronological queries
CREATE INDEX idx_comments_platform     ON meta_comments(platform);
CREATE INDEX idx_comments_created_time ON meta_comments(created_time);

-- Likes: platform filter
CREATE INDEX idx_likes_platform        ON meta_likes(platform);

-- Connections: compound index for type-specific queries
CREATE INDEX idx_connections_platform_type ON meta_connections(platform, connection_type);

-- Messages: platform, time, and conversation lookups
CREATE INDEX idx_messages_platform     ON meta_messages(platform);
CREATE INDEX idx_messages_created_time ON meta_messages(created_time);
CREATE INDEX idx_messages_conversation ON meta_messages(conversation_name);
```

### 3.4 Schema Design Decisions

| Decision                                          | Rationale                                                                                   |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| **JSONB `raw_data` column on every parsed table** | Preserves the original source data alongside parsed fields — nothing is lost during parsing |
| **JSONB `json_data` in `meta_raw_files`**         | Lossless archive of every original JSON file — the "source of truth" layer                  |
| **`platform` CHECK constraint**                   | Enforces data integrity — only `'instagram'` or `'facebook'` values accepted                |
| **`BIGSERIAL` primary keys**                      | Supports large data volumes from heavy Meta users                                           |
| **`TIMESTAMPTZ` for all timestamps**              | Timezone-aware storage — critical for data exported across regions                          |
| **`source_file` on parsed tables**                | Traceability — every parsed row links back to which JSON file it came from                  |
| **GIN index on `json_data`**                      | Enables efficient JSONB containment and path queries on raw data                            |
| **Compound index on connections**                 | `(platform, connection_type)` optimizes common queries like "all Instagram followers"       |
| **Unique constraint on `(platform, file_path)`**  | Prevents duplicate imports — enables safe upsert on re-runs                                 |

---

## 4. Parser Report

### 4.1 Parser Pipeline Overview

The parser operates in a **3-stage pipeline**:

| Stage                  | Script                         | Description                                                                                                     |
| ---------------------- | ------------------------------ | --------------------------------------------------------------------------------------------------------------- |
| **Stage 1 — Generate** | `generate_fake_meta_export.py` | Creates synthetic JSON files mimicking real Meta exports (optional)                                             |
| **Stage 2 — Ingest**   | `import_raw_json.py`           | Recursively scans `raw_data/`, reads each `.json` file, inserts into `meta_raw_files` with upsert               |
| **Stage 3 — Parse**    | `parse_all.py`                 | Reads all rows from `meta_raw_files`, detects data type by file path, inserts into the appropriate parsed table |

### 4.2 Ingestion Logic (`import_raw_json.py`)

```
raw_data/
├── instagram/           ← platform = "instagram"
│   ├── personal_information/profile.json
│   ├── your_instagram_activity/posts.json
│   ├── your_instagram_activity/comments.json
│   ├── your_instagram_activity/likes.json
│   ├── connections/followers_and_following.json
│   └── messages/inbox/messages.json
│
└── facebook/            ← platform = "facebook"
    ├── profile_information/profile.json
    ├── posts/your_posts.json
    ├── comments_and_reactions/comments.json
    ├── comments_and_reactions/likes_and_reactions.json
    ├── friends_and_followers/friends.json
    └── messages/inbox/messages.json
```

**Key behaviors:**
- Platform is determined by the top-level folder name (`instagram` or `facebook`)
- Files are walked recursively using `Path.rglob("*.json")`
- Each file is stored as a single row in `meta_raw_files` with the full JSON payload in the `json_data` JSONB column
- **Upsert logic** via `ON CONFLICT (platform, file_path) DO UPDATE` prevents duplicate rows on re-import
- Encoding fallback: tries UTF-8 first, falls back to Latin-1 for edge cases

### 4.3 Parsing Logic (`parse_all.py`)

The universal parser reads every row from `meta_raw_files` and uses **file-path keyword matching** to route each file to the correct insert function:

| File Path Contains                            | Routes To          | Insert Function        | Target Table       |
| --------------------------------------------- | ------------------ | ---------------------- | ------------------ |
| `"profile"`                                   | Profile parser     | `insert_profile()`     | `meta_profiles`    |
| `"post"`                                      | Posts parser       | `insert_posts()`       | `meta_posts`       |
| `"comment"`                                   | Comments parser    | `insert_comments()`    | `meta_comments`    |
| `"like"` or `"reaction"`                      | Likes parser       | `insert_likes()`       | `meta_likes`       |
| `"followers"` or `"following"` or `"friends"` | Connections parser | `insert_connections()` | `meta_connections` |
| `"message"`                                   | Messages parser    | `insert_messages()`    | `meta_messages`    |

**Routing code (simplified):**
```python
file_path_lower = file_path.lower()

if "profile" in file_path_lower:       → insert_profile(cur, platform, json_data)
elif "post" in file_path_lower:        → insert_posts(cur, platform, json_data, file_path)
elif "comment" in file_path_lower:     → insert_comments(cur, platform, json_data, file_path)
elif "like"/"reaction" in ...:         → insert_likes(cur, platform, json_data, file_path)
elif "followers"/"following"/"friends": → insert_connections(cur, platform, json_data, file_path)
elif "message" in file_path_lower:     → insert_messages(cur, platform, json_data, file_path)
```

### 4.4 Per-Entity Parsing Details

#### 4.4.1 Profiles
- **Input structure:** Single JSON object with top-level keys
- **Fields extracted:** `username`, `full_name` (or `name` for Facebook), `email`, `phone_number`
- **Platform handling:** Instagram uses `full_name`; Facebook uses `name` with fallback to `full_name`
- **Output:** One row per profile file

#### 4.4.2 Posts
- **Input structure:** JSON array of post objects
- **Fields extracted:** `external_id`, `title`, `caption`, `post_type`, `created_time`, `media_uri`
- **Output:** One row per post in the array

#### 4.4.3 Comments
- **Input structure:** JSON array of comment objects
- **Fields extracted:** `post_external_id`, `commenter_name`, `comment_text`, `created_time`
- **Output:** One row per comment in the array

#### 4.4.4 Likes / Reactions
- **Input structure:** JSON array of like/reaction objects
- **Fields extracted:** `target_type`, `target_name`, `reaction_type`, `created_time`
- **Output:** One row per like/reaction in the array

#### 4.4.5 Connections (Followers / Following / Friends)
- **Input structure differs by platform:**
  - **Instagram:** JSON object with `"followers"` and `"following"` arrays → `connection_type` set accordingly
  - **Facebook:** JSON array of friend objects → `connection_type` hard-coded to `"friend"`
- **Fields extracted:** `name`, `username`, `profile_url`, `created_time`
- **Output:** One row per person per connection type

#### 4.4.6 Messages
- **Input structure:** JSON object with a `"conversations"` array, each containing a `"messages"` array
- **Fields extracted:** `conversation_name`, `sender_name`, `message_text`, `created_time`
- **Output:** One row per individual message, tagged with its conversation name

### 4.5 Safety & Idempotency

| Feature                   | Implementation                                                                                     |
| ------------------------- | -------------------------------------------------------------------------------------------------- |
| **Clear before re-parse** | `clear_parsed_tables()` deletes all rows from all 6 parsed tables before re-parsing                |
| **Transaction safety**    | Entire parse runs in a single transaction; on error → `conn.rollback()`                            |
| **Type guards**           | Each insert function checks `isinstance(data, list)` or `isinstance(data, dict)` before iterating  |
| **Null safety**           | `parse_time()` returns `None` for missing timestamps; `.get()` used everywhere for optional fields |

---

## 5. Synthetic Data Summary

The fake data generator (`generate_fake_meta_export.py`) produces **12 JSON files** across both platforms:

| Platform  | File                                              | Records Generated                         |
| --------- | ------------------------------------------------- | ----------------------------------------- |
| Instagram | `personal_information/profile.json`               | 1 profile                                 |
| Instagram | `your_instagram_activity/posts.json`              | 3 posts                                   |
| Instagram | `your_instagram_activity/comments.json`           | 3 comments                                |
| Instagram | `your_instagram_activity/likes.json`              | 2 likes                                   |
| Instagram | `connections/followers_and_following.json`        | 4 connections (2 followers + 2 following) |
| Instagram | `messages/inbox/messages.json`                    | 4 messages (2 conversations × 2 msgs)     |
| Facebook  | `profile_information/profile.json`                | 1 profile                                 |
| Facebook  | `posts/your_posts.json`                           | 2 posts                                   |
| Facebook  | `comments_and_reactions/comments.json`            | 2 comments                                |
| Facebook  | `comments_and_reactions/likes_and_reactions.json` | 2 likes                                   |
| Facebook  | `friends_and_followers/friends.json`              | 2 friends                                 |
| Facebook  | `messages/inbox/messages.json`                    | 2 messages (1 conversation × 2 msgs)      |

**After full pipeline execution, the database contains:**

| Table              | Total Rows | Instagram | Facebook |
| ------------------ | ---------- | --------- | -------- |
| `meta_raw_files`   | 12         | 6         | 6        |
| `meta_profiles`    | 2          | 1         | 1        |
| `meta_posts`       | 5          | 3         | 2        |
| `meta_comments`    | 5          | 3         | 2        |
| `meta_likes`       | 4          | 2         | 2        |
| `meta_connections` | 6          | 4         | 2        |
| `meta_messages`    | 6          | 4         | 2        |

---

## 6. Scripts Reference

| #   | Script                         | Purpose                                                                                  |
| --- | ------------------------------ | ---------------------------------------------------------------------------------------- |
| 1   | `db.py`                        | Shared connection helper — reads `DATABASE_URL` from `.env`, returns psycopg2 connection |
| 2   | `run_schema.py`                | Executes `sql/schema.sql` — creates all 7 tables + indexes                               |
| 3   | `run_migration.py`             | Applies `sql/add_raw_file_unique_constraint.sql` — adds the upsert constraint            |
| 4   | `generate_fake_meta_export.py` | Creates 12 synthetic JSON files mimicking real Meta export structure                     |
| 5   | `import_raw_json.py`           | Recursively scans `raw_data/`, inserts each JSON file into `meta_raw_files`              |
| 6   | `parse_all.py`                 | **Universal parser** — routes every raw file to the correct parsed table                 |
| 7   | `parse_profiles.py`            | Profile-only parser (legacy, superseded by `parse_all.py`)                               |
| 8   | `final_summary.py`             | Prints table counts, platform breakdowns, recent posts & messages                        |
| 9   | `inspect_folder.py`            | Debug utility — prints the `raw_data/` directory tree                                    |
| 10  | `test_db.py`                   | Connection health check — prints DB name, user, PG version                               |
| 11  | `check_tables.py`              | Lists all `meta_*` tables in the database                                                |
| 12  | `check_raw_imports.py`         | Shows all records in `meta_raw_files`                                                    |
| 13  | `check_profiles.py`            | Shows all records in `meta_profiles`                                                     |

---

## 7. Execution Order (How to Run)

```bash
# 1. Setup
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt

# 2. Test connection
python scripts/test_db.py

# 3. Create schema + apply migration
python scripts/run_schema.py
python scripts/run_migration.py

# 4. Generate fake data (since real export is unavailable)
python scripts/generate_fake_meta_export.py

# 5. Import raw JSON into database
python scripts/import_raw_json.py

# 6. Parse all data into normalized tables
python scripts/parse_all.py

# 7. View final summary
python scripts/final_summary.py
```

---

## 8. Key Observations & Notes

> [!NOTE]
> **What was achieved:** A complete ETL pipeline that takes raw Meta JSON exports, stores them losslessly in PostgreSQL, and parses all 6 data types (profiles, posts, comments, likes, connections, messages) into clean normalized tables with proper indexing.

> [!WARNING]
> **Fake data disclaimer:** All data in this project is synthetic. The pipeline has been validated against the fake dataset structure. Once the real Meta export arrives, the pipeline should work without code changes — however, real exports may have additional nested structures or edge cases not covered by the synthetic data.

**What works well:**
- Clean separation of concerns: raw storage → parsing → reporting
- Lossless design: original JSON is preserved as JSONB at both the raw and parsed layers
- Idempotent operations: re-running import (upsert) and parse (clear + re-insert) is safe
- Platform-aware: handles structural differences between Instagram and Facebook exports

**Potential improvements for real data:**
- The file-path keyword matching may need expansion for real exports that have additional JSON files
- Real exports may contain encoded text (Unicode escapes) — the Latin-1 fallback covers basic cases
- Adding foreign key relationships between parsed tables (e.g., comments → posts via `external_id`) would strengthen referential integrity

---

> *This report covers the complete schema design and parser implementation for the Meta Data Parser project. All data shown is synthetic/fake, generated for validation purposes.*
