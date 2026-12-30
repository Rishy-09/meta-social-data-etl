import json
from pathlib import Path
from db import get_connection

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "raw_data"

PLATFORMS = ["instagram", "facebook"]


def load_json_file(file_path: Path):
    """
    Load one JSON file safely.
    """
    try:
        with file_path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except UnicodeDecodeError:
        with file_path.open("r", encoding="latin-1") as f:
            return json.load(f)


def import_file(conn, platform: str, file_path: Path):
    """
    Insert one JSON file into meta_raw_files.
    """
    relative_path = file_path.relative_to(RAW_DATA_DIR)

    json_data = load_json_file(file_path)

    with conn.cursor() as cur:
                cur.execute(
            """
            INSERT INTO meta_raw_files (
                platform,
                file_path,
                file_name,
                json_data
            )
            VALUES (%s, %s, %s, %s::jsonb)
            ON CONFLICT (platform, file_path)
            DO UPDATE SET
                file_name = EXCLUDED.file_name,
                json_data = EXCLUDED.json_data,
                imported_at = NOW();
            """,
            (
                platform,
                str(relative_path),
                file_path.name,
                json.dumps(json_data),
            ),
        )


def main():
    conn = get_connection()

    total_imported = 0

    try:
        for platform in PLATFORMS:
            platform_dir = RAW_DATA_DIR / platform

            if not platform_dir.exists():
                print(f"Skipping missing folder: {platform_dir}")
                continue

            json_files = list(platform_dir.rglob("*.json"))

            print(f"\nPlatform: {platform}")
            print(f"JSON files found: {len(json_files)}")

            for file_path in json_files:
                print(f"Importing: {file_path.relative_to(BASE_DIR)}")
                import_file(conn, platform, file_path)
                total_imported += 1

        conn.commit()
        print(f"\nDone. Imported {total_imported} JSON files into meta_raw_files.")

    except Exception as e:
        conn.rollback()
        print("\nImport failed. Rolled back changes.")
        print(e)

    finally:
        conn.close()


if __name__ == "__main__":
    main()