"""Browse and manage the post queue database."""

import argparse
import json
import sqlite3
import sys
import textwrap

from utils import DB_PATH


def list_posts(conn, status_filter=None):
    """List all posts in the queue."""
    query = "SELECT id, source_title, status, created_at FROM posts"
    params = ()
    if status_filter:
        query += " WHERE status = ?"
        params = (status_filter,)
    query += " ORDER BY created_at DESC, id DESC"

    rows = conn.execute(query, params).fetchall()
    if not rows:
        print("No posts in queue." + (f" (filter: {status_filter})" if status_filter else ""))
        return

    print(f"\n{'ID':>4}  {'Status':<10}  {'Date':<12}  Title")
    print("-" * 70)
    for row in rows:
        post_id, title, status, created = row
        print(f"{post_id:>4}  {status:<10}  {created:<12}  {title[:45]}")
    print(f"\n{len(rows)} post(s) total.\n")


def show_post(conn, post_id):
    """Show full details of a single post."""
    row = conn.execute(
        "SELECT * FROM posts WHERE id = ?", (post_id,)
    ).fetchone()
    if not row:
        print(f"Post #{post_id} not found.")
        return

    cols = [d[0] for d in conn.execute("SELECT * FROM posts LIMIT 0").description]
    post = dict(zip(cols, row))

    print(f"\n{'=' * 60}")
    print(f"  Post #{post['id']}: {post['source_title']}")
    print(f"  Status: {post['status']}  |  Created: {post['created_at']}")
    print(f"  Source: {post['source_url']}")
    print(f"{'=' * 60}")

    thread = json.loads(post["twitter_thread"])
    print("\n--- Twitter Thread ---")
    for i, tweet in enumerate(thread):
        print(f"  [{i + 1}] ({len(tweet)} chars) {tweet}")

    print(f"\n--- LinkedIn Post ---")
    wrapped = textwrap.fill(post["linkedin_body"], width=72,
                            initial_indent="  ", subsequent_indent="  ")
    print(wrapped)
    print()


def mark_post(conn, post_id, new_status):
    """Update a post's status."""
    result = conn.execute(
        "UPDATE posts SET status = ? WHERE id = ?", (new_status, post_id)
    )
    conn.commit()
    if result.rowcount:
        print(f"Post #{post_id} marked as '{new_status}'.")
    else:
        print(f"Post #{post_id} not found.")


def delete_post(conn, post_id):
    """Delete a post from the queue."""
    result = conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    if result.rowcount:
        print(f"Post #{post_id} deleted.")
    else:
        print(f"Post #{post_id} not found.")


def main():
    parser = argparse.ArgumentParser(
        description="Browse and manage the post queue",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python browse_queue.py list                  Show all posts
  python browse_queue.py list --status queued  Show only queued posts
  python browse_queue.py show 1                Show full details of post #1
  python browse_queue.py mark 1 ready          Mark post #1 as ready to publish
  python browse_queue.py mark 1 skip           Mark post #1 to skip
  python browse_queue.py delete 3              Remove post #3 from queue
        """,
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # list
    sp_list = subparsers.add_parser("list", help="List posts in queue")
    sp_list.add_argument("--status", choices=["queued", "ready", "posted", "skip"])

    # show
    sp_show = subparsers.add_parser("show", help="Show full post details")
    sp_show.add_argument("id", type=int)

    # mark
    sp_mark = subparsers.add_parser("mark", help="Change post status")
    sp_mark.add_argument("id", type=int)
    sp_mark.add_argument("status", choices=["queued", "ready", "posted", "skip"])

    # delete
    sp_delete = subparsers.add_parser("delete", help="Delete a post")
    sp_delete.add_argument("id", type=int)

    args = parser.parse_args()

    if not DB_PATH.exists():
        print("No database found. Run 'save' first to create the post queue.")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)

    if args.command == "list":
        list_posts(conn, args.status)
    elif args.command == "show":
        show_post(conn, args.id)
    elif args.command == "mark":
        mark_post(conn, args.id, args.status)
    elif args.command == "delete":
        delete_post(conn, args.id)

    conn.close()


if __name__ == "__main__":
    main()
