# Post Queue Database

## Goal
Store approved drafts in a SQLite database so you can accumulate posts over time and decide later which ones to publish.

## Scripts
- `execution/save_to_db.py` — Save approved drafts from `.tmp/drafts/` into the database
- `execution/browse_queue.py` — Browse, view, and manage posts in the queue

## Database
- File: `posts.db` (project root, gitignored)
- Table: `posts` with columns: id, source_title, source_url, twitter_thread, twitter_hashtags, linkedin_body, linkedin_hashtags, status, created_at, posted_at, platform_posted

## Post Statuses
- `queued` — saved but not yet selected for posting
- `ready` — selected for next publish run
- `posted` — already published
- `skip` — decided not to post

## Usage

### Save approved drafts to queue
```bash
python execution/save_to_db.py
python execution/save_to_db.py --date 2026-02-15
```

### Browse the queue
```bash
python execution/browse_queue.py list                  # all posts
python execution/browse_queue.py list --status queued  # only queued
python execution/browse_queue.py show 1                # full details of post #1
python execution/browse_queue.py mark 1 ready          # mark for publishing
python execution/browse_queue.py mark 1 skip           # skip this post
python execution/browse_queue.py delete 3              # remove from queue
```

### Workflow
1. Run the pipeline (gather → summarize → draft → review)
2. `save` approved drafts to DB
3. Browse queue any time, mark posts as `ready` when you want to publish
4. Phase 2: publish script reads `ready` posts from DB

## Edge Cases
- Duplicate detection: posts with the same source_url won't be saved twice
- Empty queue: commands display helpful messages
