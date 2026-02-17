"""Interactive CLI for reviewing social media drafts."""

import argparse
import sys
import textwrap

from utils import DRAFTS_DIR, load_json, save_json, today_str


def display_draft(item, index, total):
    """Display a single draft for review."""
    print(f"\n{'=' * 60}")
    print(f"  Draft {index + 1}/{total}: {item['source_title'][:70]}")
    print(f"  Source: {item['source_url']}")
    print(f"{'=' * 60}")

    print("\n--- Twitter Thread ---")
    for i, tweet in enumerate(item["twitter"]["thread"]):
        char_count = len(tweet)
        print(f"  [{i + 1}] ({char_count} chars) {tweet}")

    print(f"\n--- LinkedIn Post ---")
    wrapped = textwrap.fill(item["linkedin"]["body"], width=72, initial_indent="  ", subsequent_indent="  ")
    print(wrapped)
    print()


def edit_twitter(item):
    """Allow inline editing of tweets."""
    print("Edit Twitter thread (press Enter to keep current, type new text to replace):")
    new_thread = []
    for i, tweet in enumerate(item["twitter"]["thread"]):
        print(f"  Current [{i + 1}]: {tweet}")
        edited = input(f"  New [{i + 1}]: ").strip()
        new_thread.append(edited if edited else tweet)
    item["twitter"]["thread"] = new_thread
    return item


def edit_linkedin(item):
    """Allow inline editing of LinkedIn post."""
    print("Edit LinkedIn post (type new text, or press Enter to keep current):")
    print(f"  Current: {item['linkedin']['body'][:100]}...")
    edited = input("  New (full text): ").strip()
    if edited:
        item["linkedin"]["body"] = edited
    return item


def main():
    parser = argparse.ArgumentParser(description="Review social media drafts")
    parser.add_argument("--date", type=str, default=None)
    args = parser.parse_args()

    date = args.date or today_str()
    drafts_path = DRAFTS_DIR / f"drafts_{date}.json"

    if not drafts_path.exists():
        print(f"No drafts found for {date}. Run 'draft' first.")
        sys.exit(1)

    data = load_json(drafts_path)
    items = data["items"]
    pending = [i for i, item in enumerate(items) if item["status"] == "pending_review"]

    if not pending:
        print("All drafts have already been reviewed.")
        return

    print(f"\n{len(pending)} draft(s) pending review.\n")

    for idx in pending:
        item = items[idx]
        display_draft(item, idx, len(items))

        while True:
            choice = input("[a]pprove / [e]dit / [r]eject / [s]kip / [q]uit: ").strip().lower()
            if choice in ("a", "e", "r", "s", "q"):
                break
            print("Invalid choice. Try again.")

        if choice == "a":
            item["status"] = "approved"
            print("  -> Approved")
        elif choice == "e":
            edit_twitter(item)
            edit_linkedin(item)
            item["status"] = "approved"
            print("  -> Edited and approved")
        elif choice == "r":
            item["status"] = "rejected"
            print("  -> Rejected")
        elif choice == "s":
            print("  -> Skipped")
        elif choice == "q":
            print("Saving progress and quitting.")
            save_json(drafts_path, data)
            return

        # Save after each decision (crash-safe)
        save_json(drafts_path, data)

    approved = sum(1 for item in items if item["status"] == "approved")
    rejected = sum(1 for item in items if item["status"] == "rejected")
    pending_left = sum(1 for item in items if item["status"] == "pending_review")
    print(f"\nReview complete: {approved} approved, {rejected} rejected, {pending_left} still pending.")


if __name__ == "__main__":
    main()
