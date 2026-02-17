"""Save approved drafts to the SQLite post queue database."""

import argparse
import sqlite3
import json
import sys

from utils import DB_PATH, DRAFTS_DIR, load_json, today_str


def init_db(conn):
    """Create the posts table if it doesn't exist."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_title TEXT NOT NULL,
            source_url TEXT NOT NULL,
            twitter_thread TEXT NOT NULL,
            twitter_hashtags TEXT NOT NULL,
            linkedin_body TEXT NOT NULL,
            linkedin_hashtags TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'queued',
            created_at TEXT NOT NULL,
            posted_at TEXT,
            platform_posted TEXT
        )
    """)
    conn.commit()


def save_drafts(conn, items, date):
    """Save approved/edited drafts to the database."""
    saved = 0
    for item in items:
        if item["status"] not in ("approved", "edited"):
            continue

        # Check for duplicates by source_url
        existing = conn.execute(
            "SELECT id FROM posts WHERE source_url = ?", (item["source_url"],)
        ).fetchone()
        if existing:
            print(f"  Skipping (already in DB): {item['source_title'][:60]}")
            continue

        conn.execute(
            """INSERT INTO posts
               (source_title, source_url, twitter_thread, twitter_hashtags,
                linkedin_body, linkedin_hashtags, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 'queued', ?)""",
            (
                item["source_title"],
                item["source_url"],
                json.dumps(item["twitter"]["thread"]),
                json.dumps(item["twitter"]["hashtags"]),
                item["linkedin"]["body"],
                json.dumps(item["linkedin"]["hashtags"]),
                date,
            ),
        )
        saved += 1
        print(f"  Saved: {item['source_title'][:60]}")

    conn.commit()
    return saved


def main():
    parser = argparse.ArgumentParser(description="Save approved drafts to post queue DB")
    parser.add_argument("--date", type=str, default=None)
    args = parser.parse_args()

    date = args.date or today_str()
    drafts_path = DRAFTS_DIR / f"drafts_{date}.json"

    if not drafts_path.exists():
        print(f"No drafts found for {date}.")
        sys.exit(1)

    data = load_json(drafts_path)
    approved = [i for i in data["items"] if i["status"] in ("approved", "edited")]

    if not approved:
        print("No approved drafts to save. Run 'review' first.")
        sys.exit(0)

    conn = sqlite3.connect(DB_PATH)
    init_db(conn)

    print(f"Saving {len(approved)} approved draft(s) to {DB_PATH}...")
    saved = save_drafts(conn, data["items"], date)
    conn.close()

    print(f"Done. {saved} new post(s) added to queue.")


if __name__ == "__main__":
    main()
