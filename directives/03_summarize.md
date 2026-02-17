# Summarize Gathered Content

## Goal
Produce concise summaries of gathered AI/ML content, ranking by relevance and selecting the top items.

## Inputs
- Raw JSON files from `.tmp/raw/` (arxiv + blogs for today's date)
- Top N selection: configurable (default 5)

## Script
`execution/summarize.py`

## Usage
```bash
python execution/summarize.py
python execution/summarize.py --top-n 10
python execution/summarize.py --date 2026-02-15
```

## Output
`.tmp/summaries/summaries_YYYY-MM-DD.json` — array of objects:
```json
{
  "title": "...",
  "source_url": "...",
  "source_type": "arxiv|blog",
  "summary": "One paragraph summary...",
  "key_takeaway": "Single sentence practitioner takeaway...",
  "relevance_score": 8
}
```

## How It Works
- Loads all raw files for the target date
- Sends each item's abstract/snippet to OpenAI API (GPT-4o) for summarization
- GPT-4o scores each item 1-10 on relevance to AI/ML practitioners
- Selects top N by relevance score
- Requires `OPENAI_API_KEY` in `.env`

## Edge Cases
- No raw files for today: exit with message suggesting to run gather first
- API rate limit: script uses sequential calls with no parallelism
- Empty abstract/snippet: skip item, log warning
