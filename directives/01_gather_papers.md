# Gather arXiv Papers

## Goal
Fetch recent AI/ML research papers from arXiv.

## Inputs
- Search categories: `cs.AI`, `cs.LG`, `cs.CL`
- Lookback window: configurable (default 3 days)
- Max results per category: configurable (default 20)

## Script
`execution/gather_arxiv.py`

## Usage
```bash
python execution/gather_arxiv.py
python execution/gather_arxiv.py --days-back 5 --max-results 30
python execution/gather_arxiv.py --categories cs.AI cs.CL
```

## Output
`.tmp/raw/arxiv_YYYY-MM-DD.json` — array of objects:
```json
{
  "title": "...",
  "authors": ["..."],
  "abstract": "...",
  "url": "https://arxiv.org/abs/...",
  "published": "2026-02-15",
  "categories": ["cs.AI", "cs.LG"]
}
```

## Edge Cases
- arXiv API rate limit: script adds 3-second delay between category queries
- Duplicate papers across categories: deduplicated by arXiv ID
- Empty results for a category: logged, not treated as error
- Network timeout: script retries once, then fails gracefully with message
