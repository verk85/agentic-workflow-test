"""Fetch recent AI/ML blog posts via RSS feeds."""

import argparse
import html
import re
from datetime import datetime, timedelta, timezone
from time import mktime

import feedparser

from utils import RAW_DIR, ensure_dirs, save_json, today_str


FEEDS = [
    {"name": "HuggingFace Blog", "url": "https://huggingface.co/blog/feed.xml"},
    {"name": "Google AI Blog", "url": "https://blog.google/technology/ai/rss/"},
    {"name": "OpenAI Blog", "url": "https://openai.com/blog/rss.xml"},
    {"name": "DeepLearning.AI The Batch", "url": "https://www.deeplearning.ai/the-batch/feed/"},
]


def strip_html(text):
    """Remove HTML tags and decode entities."""
    clean = re.sub(r"<[^>]+>", "", text)
    return html.unescape(clean).strip()


def parse_feed(feed_info, max_per_feed, cutoff):
    """Parse a single RSS feed and return recent posts."""
    posts = []
    print(f"Fetching: {feed_info['name']}")

    try:
        feed = feedparser.parse(feed_info["url"])
    except Exception as e:
        print(f"  Warning: failed to fetch {feed_info['name']}: {e}")
        return posts

    if feed.bozo and not feed.entries:
        print(f"  Warning: malformed feed from {feed_info['name']}, skipping")
        return posts

    count = 0
    for entry in feed.entries:
        if count >= max_per_feed:
            break

        # Parse published date
        published_parsed = entry.get("published_parsed") or entry.get("updated_parsed")
        if not published_parsed:
            continue

        pub_date = datetime.fromtimestamp(mktime(published_parsed), tz=timezone.utc)
        if pub_date < cutoff:
            continue

        # Extract summary snippet
        summary = entry.get("summary", "") or entry.get("description", "")
        summary = strip_html(summary)[:500]

        posts.append({
            "title": entry.get("title", "Untitled"),
            "source": feed_info["name"],
            "summary_snippet": summary,
            "url": entry.get("link", ""),
            "published": pub_date.strftime("%Y-%m-%d"),
        })
        count += 1

    print(f"  Found {count} recent posts")
    return posts


def main():
    parser = argparse.ArgumentParser(description="Gather AI/ML blog posts via RSS")
    parser.add_argument("--days-back", type=int, default=7)
    parser.add_argument("--max-per-feed", type=int, default=5)
    args = parser.parse_args()

    ensure_dirs()
    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=args.days_back)

    all_posts = []
    for feed_info in FEEDS:
        all_posts.extend(parse_feed(feed_info, args.max_per_feed, cutoff))

    output_path = RAW_DIR / f"blogs_{today_str()}.json"
    save_json(output_path, all_posts)
    print(f"Saved {len(all_posts)} blog posts to {output_path}")


if __name__ == "__main__":
    main()
