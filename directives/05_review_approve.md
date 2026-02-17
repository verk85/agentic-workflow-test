# Review and Approve Drafts

## Goal
Present social media drafts for human review. User approves, edits, or rejects each draft before publishing.

## Inputs
- Drafts from `.tmp/drafts/drafts_YYYY-MM-DD.json`

## Script
`execution/review_cli.py`

## Usage
```bash
python execution/review_cli.py
python execution/review_cli.py --date 2026-02-15
```

## Flow
For each draft with `status: "pending_review"`:
1. Display the Twitter thread and LinkedIn post
2. User chooses:
   - `[a]pprove` — mark as approved, ready for publishing
   - `[e]dit` — open text for inline editing, then approve
   - `[r]eject` — mark as rejected, will not be published
   - `[s]kip` — leave as pending for later review
   - `[q]uit` — stop reviewing, save progress

## Output
Same drafts file, updated with new `status` values: `approved`, `rejected`, or `edited`.

## Edge Cases
- No drafts file: exit with message suggesting to run draft first
- All drafts already reviewed: display message, exit
- Crash during review: file is saved after each decision (crash-safe)
