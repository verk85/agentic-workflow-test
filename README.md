# AI/ML Content Pipeline

An agentic workflow that gathers AI/ML research, summarizes it, and generates social media drafts for Twitter/X and LinkedIn. Built on a 3-layer architecture (Directives → Orchestration → Execution) for reliability and maintainability.

## How It Works

```
Gather → Summarize → Draft → Review → Save to DB → Export → Post
```

1. **Gather** — Fetches recent papers from arXiv and blog posts via RSS
2. **Summarize** — Ranks and summarizes content using an LLM (OpenAI GPT-4o)
3. **Draft** — Generates Twitter threads and LinkedIn posts from summaries
4. **Review** — Interactive CLI for approving, editing, or rejecting drafts
5. **Save** — Stores approved drafts in a SQLite post queue database
6. **Export** — Generates raw copy-paste text files for each platform
7. **Post** — Copy-paste exported files into Twitter/X and LinkedIn

## Quick Start

```bash
# 1. Clone and set up
git clone https://github.com/verk85/agentic-workflow-test.git
cd agentic-workflow-test
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Add your OpenAI API key
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# 3. Run the pipeline
python orchestrator.py gather --days-back 3
python orchestrator.py summarize
python orchestrator.py draft
python orchestrator.py review
python orchestrator.py save
python orchestrator.py export --all
```

Or run everything at once:
```bash
python orchestrator.py run-all
```

## Commands

| Command | Description |
|---------|-------------|
| `python orchestrator.py gather` | Fetch arXiv papers + blog posts |
| `python orchestrator.py summarize` | Summarize gathered content via LLM |
| `python orchestrator.py draft` | Generate Twitter/LinkedIn drafts |
| `python orchestrator.py review` | Interactive approve/edit/reject |
| `python orchestrator.py save` | Save approved drafts to SQLite DB |
| `python orchestrator.py export --all` | Export posts as copy-paste .txt files |
| `python orchestrator.py queue list` | List all posts in the queue |
| `python orchestrator.py queue show 1` | Show full details of a post |
| `python orchestrator.py queue mark 1 posted` | Update post status |
| `python orchestrator.py run-all` | Run full pipeline end-to-end |

## Project Structure

```
├── CLAUDE.md                # Agent instructions (3-layer architecture)
├── orchestrator.py          # CLI entrypoint
├── requirements.txt         # Python dependencies
├── .env.example             # API key template
├── directives/              # Markdown SOPs (what to do)
│   ├── 01_gather_papers.md
│   ├── 02_gather_blogs.md
│   ├── 03_summarize.md
│   ├── 04_generate_drafts.md
│   ├── 05_review_approve.md
│   ├── 06_publish.md
│   └── 07_post_queue.md
├── execution/               # Python scripts (doing the work)
│   ├── utils.py
│   ├── gather_arxiv.py
│   ├── gather_blogs.py
│   ├── summarize.py
│   ├── generate_drafts.py
│   ├── review_cli.py
│   ├── save_to_db.py
│   ├── browse_queue.py
│   └── export_posts.py
└── .tmp/                    # Intermediate data (gitignored)
    ├── raw/                 # Gathered papers and blog posts
    ├── summaries/           # LLM-generated summaries
    ├── drafts/              # Social media draft JSONs
    └── export/              # Copy-paste ready .txt files
```

## Architecture

Based on the [3-layer agentic architecture](AGENTS_Example.MD):

- **Layer 1 (Directives)** — Markdown SOPs in `directives/` defining goals, inputs, scripts, outputs, and edge cases
- **Layer 2 (Orchestration)** — The AI agent reads directives and calls scripts in order. The `orchestrator.py` CLI also lets you run steps manually
- **Layer 3 (Execution)** — Deterministic Python scripts in `execution/` that handle API calls, data processing, and file I/O

## Configuration

Copy `.env.example` to `.env` and configure:

```bash
OPENAI_API_KEY=sk-...       # Required for summarize and draft steps
```

Optional flags:
- `--days-back N` — How far back to look for content (default: 3 for arXiv, 7 for blogs)
- `--top-n N` — How many top summaries to keep (default: 5)
- `--date YYYY-MM-DD` — Target a specific date instead of today

## License

Apache 2.0
