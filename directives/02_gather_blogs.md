# Gather AI/ML Blog Posts

## Goal
Scrape recent posts from AI/ML blogs via RSS feeds.

## Inputs
- RSS feed URLs (configured in script)
- Lookback window: configurable (default 7 days)
- Max posts per feed: configurable (default 5)

## Script
`execution/gather_blogs.py`

## Usage
```bash
python execution/gather_blogs.py
python execution/gather_blogs.py --days-back 14 --max-per-feed 10
```

## Output
`.tmp/raw/blogs_YYYY-MM-DD.json` — array of objects:
```json
{
  "title": "...",
  "source": "HuggingFace Blog",
  "summary_snippet": "First ~500 chars of content...",
  "url": "https://...",
  "published": "2026-02-14"
}
```

## RSS Feeds
- HuggingFace Blog
- Google AI Blog
- OpenAI Blog
- DeepLearning.AI The Batch

## Edge Cases
- Feed is down or returns error: log warning, skip, continue with other feeds
- Malformed RSS entries (missing date): skip entry
- Posts older than lookback window: filtered out
- To add a new feed: add it to the `FEEDS` list in the script
