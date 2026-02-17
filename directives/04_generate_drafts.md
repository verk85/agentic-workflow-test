# Generate Social Media Drafts

## Goal
Generate Twitter/X thread and LinkedIn post drafts from summaries.

## Inputs
- Summaries from `.tmp/summaries/summaries_YYYY-MM-DD.json`

## Script
`execution/generate_drafts.py`

## Usage
```bash
python execution/generate_drafts.py
python execution/generate_drafts.py --date 2026-02-15
```

## Output
`.tmp/drafts/drafts_YYYY-MM-DD.json`:
```json
{
  "generated_at": "2026-02-16T10:00:00Z",
  "items": [
    {
      "id": "draft_001",
      "source_title": "...",
      "source_url": "...",
      "twitter": {
        "thread": ["Tweet 1 (max 280 chars)", "Tweet 2..."],
        "hashtags": ["#AI", "#MachineLearning"]
      },
      "linkedin": {
        "body": "Full LinkedIn post text...",
        "hashtags": ["#AI", "#MachineLearning"]
      },
      "status": "pending_review"
    }
  ]
}
```

## Constraints
- Twitter: each tweet max 280 characters, threads of 2-4 tweets
- LinkedIn: 150-300 words, professional but accessible tone
- Tone: informative, practitioner-focused, no hype
- Always include source URL in the post
- Requires `OPENAI_API_KEY` in `.env`

## Edge Cases
- No summaries file: exit with message suggesting to run summarize first
- Generated tweet exceeds 280 chars: script validates and truncates
