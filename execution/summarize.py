"""Summarize gathered AI/ML content using the OpenAI API."""

import argparse
import json
import sys
from pathlib import Path

from openai import OpenAI

from utils import (
    RAW_DIR,
    SUMMARIES_DIR,
    ensure_dirs,
    load_env,
    load_json,
    save_json,
    today_str,
)

MODEL = "gpt-4o"

SUMMARIZE_PROMPT = """You are an AI/ML research summarizer for practitioners.

Given the following content, produce a JSON object with these fields:
- "summary": A concise one-paragraph summary (2-4 sentences)
- "key_takeaway": A single sentence highlighting the most important insight for ML practitioners
- "relevance_score": An integer 1-10 rating how relevant/impactful this is for AI/ML engineers (10 = breakthrough, 1 = niche/minor)

Content title: {title}
Content source: {source}
Content:
{content}

Respond with ONLY valid JSON, no markdown fences."""


def summarize_item(client, item, source_type):
    """Summarize a single content item via OpenAI API."""
    content = item.get("abstract") or item.get("summary_snippet") or ""
    if not content.strip():
        return None

    source = item.get("source", "arXiv") if source_type == "blog" else "arXiv"

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=500,
        messages=[{
            "role": "user",
            "content": SUMMARIZE_PROMPT.format(
                title=item["title"],
                source=source,
                content=content[:2000],
            ),
        }],
    )

    try:
        result = json.loads(response.choices[0].message.content)
        return {
            "title": item["title"],
            "source_url": item["url"],
            "source_type": source_type,
            "summary": result["summary"],
            "key_takeaway": result["key_takeaway"],
            "relevance_score": int(result["relevance_score"]),
        }
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        print(f"  Warning: failed to parse summary for '{item['title']}': {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Summarize gathered content")
    parser.add_argument("--top-n", type=int, default=5)
    parser.add_argument("--date", type=str, default=None, help="Date to process (YYYY-MM-DD)")
    args = parser.parse_args()

    load_env()
    ensure_dirs()

    date = args.date or today_str()
    client = OpenAI()

    # Load raw files for the target date
    items = []
    arxiv_path = RAW_DIR / f"arxiv_{date}.json"
    blogs_path = RAW_DIR / f"blogs_{date}.json"

    if arxiv_path.exists():
        for item in load_json(arxiv_path):
            items.append((item, "arxiv"))
    if blogs_path.exists():
        for item in load_json(blogs_path):
            items.append((item, "blog"))

    if not items:
        print(f"No raw data found for {date}. Run 'gather' first.")
        sys.exit(1)

    print(f"Summarizing {len(items)} items...")

    summaries = []
    for item, source_type in items:
        print(f"  Summarizing: {item['title'][:80]}")
        result = summarize_item(client, item, source_type)
        if result:
            summaries.append(result)

    # Sort by relevance and take top N
    summaries.sort(key=lambda x: x["relevance_score"], reverse=True)
    top = summaries[: args.top_n]

    output_path = SUMMARIES_DIR / f"summaries_{date}.json"
    save_json(output_path, top)
    print(f"Saved top {len(top)} summaries to {output_path}")


if __name__ == "__main__":
    main()
