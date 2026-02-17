"""Export posts from the queue as ready-to-copy text files."""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

from utils import DB_PATH, TMP_DIR


EXPORT_DIR = TMP_DIR / "export"


def export_post(post, export_dir):
    """Export a single post as separate copy-paste-ready files."""
    safe_title = "".join(c if c.isalnum() or c in " -_" else "" for c in post["source_title"])
    safe_title = safe_title[:50].strip().replace(" ", "_")
    base = f"post_{post['id']:03d}_{safe_title}"

    thread = json.loads(post["twitter_thread"])
    files_created = []

    # --- Twitter: one file per tweet ---
    for i, tweet in enumerate(thread):
        filepath = export_dir / f"{base}_tweet_{i + 1}.txt"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(tweet)
        files_created.append(filepath)

    # --- LinkedIn: one file with the full post ---
    filepath = export_dir / f"{base}_linkedin.txt"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(post["linkedin_body"])
    files_created.append(filepath)

    return files_created


def main():
    parser = argparse.ArgumentParser(description="Export posts as copy-paste text files")
    parser.add_argument("--status", default="ready",
                        choices=["queued", "ready"],
                        help="Export posts with this status (default: ready)")
    parser.add_argument("--all", action="store_true",
                        help="Export all queued + ready posts")
    args = parser.parse_args()

    if not DB_PATH.exists():
        print("No database found. Run 'save' first.")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    if args.all:
        rows = conn.execute(
            "SELECT * FROM posts WHERE status IN ('queued', 'ready') ORDER BY id"
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM posts WHERE status = ? ORDER BY id", (args.status,)
        ).fetchall()

    if not rows:
        print(f"No posts with status '{args.status}' to export.")
        print("Tip: mark posts as 'ready' first: python browse_queue.py mark <id> ready")
        sys.exit(0)

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Exporting {len(rows)} post(s) to {EXPORT_DIR}/\n")
    for row in rows:
        post = dict(row)
        files = export_post(post, EXPORT_DIR)
        print(f"  Post #{post['id']}: {post['source_title'][:50]}")
        for f in files:
            print(f"    -> {f.name}")

    print(f"\nDone. Each file contains raw text — select all, copy, paste.")


if __name__ == "__main__":
    main()
