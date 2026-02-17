"""Fetch recent AI/ML papers from arXiv."""

import argparse
import time
from datetime import datetime, timedelta

import arxiv

from utils import RAW_DIR, ensure_dirs, save_json, today_str


DEFAULT_CATEGORIES = ["cs.AI", "cs.LG", "cs.CL"]
DELAY_BETWEEN_QUERIES = 3  # seconds, to respect arXiv rate limits


def fetch_papers(categories, max_results, days_back):
    """Fetch papers from arXiv for the given categories."""
    cutoff = datetime.now().astimezone() - timedelta(days=days_back)
    seen_ids = set()
    papers = []

    for i, cat in enumerate(categories):
        if i > 0:
            time.sleep(DELAY_BETWEEN_QUERIES)

        print(f"Searching arXiv category: {cat}")
        client = arxiv.Client()
        search = arxiv.Search(
            query=f"cat:{cat}",
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
        )

        count = 0
        for result in client.results(search):
            if result.published < cutoff:
                break

            paper_id = result.entry_id.split("/")[-1]
            if paper_id in seen_ids:
                continue
            seen_ids.add(paper_id)

            papers.append({
                "title": result.title,
                "authors": [a.name for a in result.authors[:5]],
                "abstract": result.summary,
                "url": result.entry_id,
                "published": result.published.strftime("%Y-%m-%d"),
                "categories": [c for c in result.categories],
            })
            count += 1

        print(f"  Found {count} new papers in {cat}")

    return papers


def main():
    parser = argparse.ArgumentParser(description="Gather arXiv papers")
    parser.add_argument("--categories", nargs="+", default=DEFAULT_CATEGORIES)
    parser.add_argument("--max-results", type=int, default=20)
    parser.add_argument("--days-back", type=int, default=3)
    args = parser.parse_args()

    ensure_dirs()
    papers = fetch_papers(args.categories, args.max_results, args.days_back)

    output_path = RAW_DIR / f"arxiv_{today_str()}.json"
    save_json(output_path, papers)
    print(f"Saved {len(papers)} papers to {output_path}")


if __name__ == "__main__":
    main()
