# Meta Social Data ETL

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-JSONB-4169E1?logo=postgresql&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-Compatible-3FCF8E?logo=supabase&logoColor=white)
![License](https://img.shields.io/github/license/Rishy-09/meta-social-data-etl)
![Last Commit](https://img.shields.io/github/last-commit/Rishy-09/meta-social-data-etl)

A Python ETL pipeline for transforming Facebook and Instagram data exports into structured, queryable PostgreSQL datasets.

The pipeline preserves original JSON payloads in PostgreSQL `JSONB`, normalizes common social-data entities into dedicated tables, and includes a reproducible synthetic dataset for end-to-end testing.

> **Data notice:** All sample data included in this repository is synthetic and generated programmatically. No personal Facebook or Instagram export is included.

[Technical Report](docs/schema-and-parser-report.md) · [Supabase](https://supabase.com/) · [Meta Download Your Information](https://www.facebook.com/dyi)

---

## Overview

Meta's "Download Your Information" exports contain nested JSON files covering profiles, posts, comments, reactions, connections, messages, and other activity.

**Meta Social Data ETL** turns those exports into a database-oriented workflow:

```text
Meta JSON Export
      |
      v
Raw JSON Ingestion
      |
      v
PostgreSQL / JSONB
      |
      v
Universal Parser
      |
      +--> Profiles
      +--> Posts
      +--> Comments
      +--> Likes / Reactions
      +--> Connections
      +--> Messages
      |
      v
Queryable Structured Data
```

The original JSON is retained as a lossless source layer while useful fields are extracted into normalized tables.

---

## Key Features

- Recursive ingestion of Facebook and Instagram JSON exports
- Lossless raw-data storage using PostgreSQL `JSONB`
- Universal parser with file-path-based entity routing
- Seven-table PostgreSQL schema
- Platform-aware Facebook and Instagram parsing
- Safe re-imports using PostgreSQL upserts
- Transaction rollback on parser failure
- Timezone-aware timestamp storage
- GIN indexing for JSONB queries
- Synthetic Meta export generator for reproducible testing
- Supabase-compatible PostgreSQL backend
- Database summary and inspection utilities

---

## Tech Stack

| Layer           | Technology       |
| --------------- | ---------------- |
| Language        | Python 3.10+     |
| Database        | PostgreSQL       |
| Cloud Database  | Supabase         |
| Database Driver | psycopg2         |
| Data Processing | pandas           |
| Configuration   | python-dotenv    |
| Raw Storage     | PostgreSQL JSONB |

---

## Data Model

The database contains one lossless raw layer and six parsed entity tables.

| Table              | Purpose                                          |
| ------------------ | ------------------------------------------------ |
| `meta_raw_files`   | Original JSON files stored losslessly as JSONB   |
| `meta_profiles`    | Account and profile information                  |
| `meta_posts`       | Posts, captions, media references and timestamps |
| `meta_comments`    | Comments and associated metadata                 |
| `meta_likes`       | Likes and reactions                              |
| `meta_connections` | Followers, following and friends                 |
| `meta_messages`    | Direct messages and conversation context         |

The schema includes indexes for common platform, timestamp, connection, and JSONB queries.

For the complete schema rationale and parser design, see the [technical report](docs/schema-and-parser-report.md).

---

## Pipeline

### 1. Generate Synthetic Data

For testing without a personal Meta export:

```bash
python scripts/generate_fake_meta_export.py
```

The generator creates **12 synthetic JSON files** across Facebook and Instagram.

### 2. Ingest Raw JSON

```bash
python scripts/import_raw_json.py
```

Every JSON file is recursively discovered and stored in `meta_raw_files`.

A unique `(platform, file_path)` constraint enables safe re-imports using an upsert.

### 3. Parse Entities

```bash
python scripts/parse_all.py
```

The universal parser routes files according to their paths:

```text
profile                          -> meta_profiles
post                             -> meta_posts
comment                          -> meta_comments
like / reaction                  -> meta_likes
followers / following / friends  -> meta_connections
message                          -> meta_messages
```

### 4. Inspect Results

```bash
python scripts/final_summary.py
```

The summary reports table counts, platform breakdowns, recent posts, and recent messages.

---

## Verified Synthetic Dataset

The included generator produces:

| Entity            | Instagram | Facebook | Total |
| ----------------- | --------: | -------: | ----: |
| Raw JSON files    |         6 |        6 |    12 |
| Profiles          |         1 |        1 |     2 |
| Posts             |         3 |        2 |     5 |
| Comments          |         3 |        2 |     5 |
| Likes / reactions |         2 |        2 |     4 |
| Connections       |         4 |        2 |     6 |
| Messages          |         4 |        2 |     6 |

These numbers describe the current synthetic generator and should not be interpreted as results from real user data.

---

## Execution Preview

### PostgreSQL / Supabase Connection

![Successful PostgreSQL connection](docs/images/image-1.png)

### Database Schema

![Seven Meta tables created](docs/images/image-4.png)

### Synthetic Export Generation

![Synthetic Meta export generation](docs/images/image-10.png)

### Raw JSON Ingestion

![Raw JSON ingestion](docs/images/image-12.png)

### Universal Parser

![Universal parser execution](docs/images/image-14.png)

### Final Database Summary

![Final database summary](docs/images/image-15.png)

---

## Project Structure

```text
meta-social-data-etl/
|
+-- docs/
|   +-- images/
|   +-- schema-and-parser-report.md
|
+-- raw_data/
|   +-- facebook/
|   +-- instagram/
|
+-- scripts/
|   +-- db.py
|   +-- generate_fake_meta_export.py
|   +-- import_raw_json.py
|   +-- parse_all.py
|   +-- final_summary.py
|   +-- run_schema.py
|   +-- run_migration.py
|   +-- test_db.py
|   +-- check_tables.py
|   +-- check_raw_imports.py
|   +-- check_profiles.py
|   +-- inspect_folder.py
|
+-- sql/
|   +-- schema.sql
|   +-- add_raw_file_unique_constraint.sql
|
+-- .env.example
+-- .gitignore
+-- LICENSE
+-- requirements.txt
+-- README.md
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL database
- Supabase account or another PostgreSQL instance

### Clone

```bash
git clone https://github.com/<your-username>/meta-social-data-etl.git
cd meta-social-data-etl
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

On Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure the Database

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Set your PostgreSQL connection string:

```env
DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/postgres
```

> Never commit `.env` or a real database connection string.

### Initialize the Database

```bash
python scripts/test_db.py
python scripts/run_schema.py
python scripts/run_migration.py
```

### Run the Complete Demo Pipeline

```bash
python scripts/generate_fake_meta_export.py
python scripts/import_raw_json.py
python scripts/parse_all.py
python scripts/final_summary.py
```

---

## Utility Scripts

| Script                         | Purpose                                        |
| ------------------------------ | ---------------------------------------------- |
| `db.py`                        | Shared PostgreSQL connection helper            |
| `run_schema.py`                | Creates the database schema                    |
| `run_migration.py`             | Applies the raw-file uniqueness constraint     |
| `generate_fake_meta_export.py` | Generates synthetic Facebook/Instagram exports |
| `import_raw_json.py`           | Imports JSON files into the raw JSONB layer    |
| `parse_all.py`                 | Universal entity parser                        |
| `final_summary.py`             | Reports database statistics and samples        |
| `test_db.py`                   | Tests database connectivity                    |
| `check_tables.py`              | Lists generated Meta tables                    |
| `check_raw_imports.py`         | Inspects imported raw files                    |
| `check_profiles.py`            | Inspects parsed profiles                       |
| `inspect_folder.py`            | Displays the raw-data directory tree           |

`parse_profiles.py` is retained as a legacy profile-specific parser and has been superseded by `parse_all.py`.

---

## Design Decisions

**Lossless ingestion**  
Raw JSON is retained in `meta_raw_files`, while parsed tables also preserve their corresponding source payloads.

**Idempotent imports**  
`(platform, file_path)` is unique, allowing raw files to be safely re-imported.

**Traceability**  
Parsed records retain their source-file information.

**JSONB indexing**  
A GIN index supports efficient querying of raw JSON documents.

**Platform-aware parsing**  
Facebook and Instagram structures are handled independently where their export formats differ.

---

## Privacy & Security

This project is designed to process potentially sensitive personal exports.

- The repository contains only synthetic demonstration data.
- `.env` is excluded from version control.
- Database credentials must never be committed.
- Real Meta exports should remain private and outside public repositories.
- Review any export before processing or sharing it.

---

## Limitations

The parser has been validated against the included synthetic export structure.

Real Meta exports may contain:

- additional JSON files
- different nesting patterns
- new or renamed fields
- encoded text or media metadata
- platform-specific edge cases

File-path routing may therefore require expansion when testing against real exports.

---

## Roadmap

- [ ] Validate against a sanitized real-world Meta export
- [ ] Add automated parser tests
- [ ] Add foreign-key relationships where reliable identifiers exist
- [ ] Add a unified CLI
- [ ] Export parsed datasets to CSV/Excel
- [ ] Add analytics and visualization examples
- [ ] Support additional Meta export structures

---

## Documentation

For schema definitions, parser behavior, design rationale, execution details, and implementation notes:

**[Read the Schema & Parser Technical Report](docs/schema-and-parser-report.md)**

---

## Author

**Naman Chanana**

Built as a data-engineering exploration of portable social-data exports, lossless JSON ingestion, and relational parsing.

---

## License

This project is released under the [MIT License](LICENSE).
