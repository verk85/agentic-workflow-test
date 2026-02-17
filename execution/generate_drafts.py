"""Generate Twitter/X and LinkedIn drafts from summaries."""

import argparse
import json
import sys
from datetime import datetime, timezone

from openai import OpenAI

from utils import (
    DRAFTS_DIR,
    SUMMARIES_DIR,
    ensure_dirs,
    load_env,
    load_json,
    save_json,
    today_str,
    truncate,
)

MODEL = "gpt-4o"

DRAFT_PROMPT = """You are a social media content creator for an AI/ML practitioner audience.

Given the following summary, generate social media posts for Twitter/X and LinkedIn.

Title: {title}
Source URL: {source_url}
Summary: {summary}
Key Takeaway: {key_takeaway}

Requirements:
1. TWITTER THREAD: Create a thread of 2-4 tweets.
   - Each tweet MUST be under 280 characters (including spaces and URLs)
   - First tweet should hook the reader
   - Last tweet should include the source URL
   - Include 2-3 relevant hashtags in the last tweet only
   - Tone: concise, informative, no hype

2. LINKEDIN POST: Create a single post.
   - 150-300 words
   - Professional but accessible tone
   - Include the source URL
   - End with 3-5 relevant hashtags
   - Add a brief call-to-action (e.g., "What are your thoughts?")

Respond with ONLY valid JSON in this format:
{{
  "twitter": {{
    "thread": ["tweet 1 text", "tweet 2 text", "tweet 3 with URL and #hashtags"],
    "hashtags": ["#AI", "#MachineLearning"]
  }},
  "linkedin": {{
    "body": "Full LinkedIn post text including URL and hashtags",
    "hashtags": ["#AI", "#MachineLearning"]
  }}
}}"""


def generate_draft(client, summary):
    """Generate social media drafts for a single summary."""
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{
            "role": "user",
            "content": DRAFT_PROMPT.format(
                title=summary["title"],
                source_url=summary["source_url"],
                summary=summary["summary"],
                key_takeaway=summary["key_takeaway"],
            ),
        }],
    )

    try:
        result = json.loads(response.choices[0].message.content)

        # Validate tweet lengths
        validated_thread = []
        for tweet in result["twitter"]["thread"]:
            validated_thread.append(truncate(tweet, 280))
        result["twitter"]["thread"] = validated_thread

        return result
    except (json.JSONDecodeError, KeyError) as e:
        print(f"  Warning: failed to parse drafts for '{summary['title']}': {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Generate social media drafts")
    parser.add_argument("--date", type=str, default=None)
    args = parser.parse_args()

    load_env()
    ensure_dirs()

    date = args.date or today_str()
    client = OpenAI()

    summaries_path = SUMMARIES_DIR / f"summaries_{date}.json"
    if not summaries_path.exists():
        print(f"No summaries found for {date}. Run 'summarize' first.")
        sys.exit(1)

    summaries = load_json(summaries_path)
    print(f"Generating drafts for {len(summaries)} summaries...")

    items = []
    for i, summary in enumerate(summaries):
        print(f"  Drafting: {summary['title'][:80]}")
        result = generate_draft(client, summary)
        if result:
            items.append({
                "id": f"draft_{i + 1:03d}",
                "source_title": summary["title"],
                "source_url": summary["source_url"],
                "twitter": result["twitter"],
                "linkedin": result["linkedin"],
                "status": "pending_review",
            })

    output = {
        "generated_at": datetime.now(tz=timezone.utc).isoformat(),
        "items": items,
    }

    output_path = DRAFTS_DIR / f"drafts_{date}.json"
    save_json(output_path, output)
    print(f"Saved {len(items)} drafts to {output_path}")


if __name__ == "__main__":
    main()
