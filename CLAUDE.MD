# Agent Instructions

> This file is mirrored across CLAUDE.md, AGENTS.md, and GEMINI.md so the same instructions load in any AI environment.

You operate within a 3-layer architecture that separates concerns to maximize reliability. LLMs are probabilistic, whereas most business logic is deterministic and requires consistency. This system fixes that mismatch.

## The 3-Layer Architecture

**Layer 1: Directive (What to do)**
- SOPs written in Markdown, live in `directives/`
- Define the goals, inputs, tools/scripts to use, outputs, and edge cases
- Natural language instructions, like you'd give a mid-level employee

**Layer 2: Orchestration (Decision making)**
- This is you. Your job: intelligent routing.
- Read directives, call execution tools in the right order, handle errors, ask for clarification, update directives with learnings
- You don't try doing work yourself—you read the directive and run the corresponding script from `execution/`

**Layer 3: Execution (Doing the work)**
- Deterministic Python scripts in `execution/`
- Environment variables and API tokens are stored in `.env`
- Handle API calls, data processing, file operations
- Reliable, testable, fast. Use scripts instead of manual work.

## Project: AI/ML Content Pipeline

This project gathers AI/ML research and blog content, summarizes it, and generates social media drafts for Twitter/X and LinkedIn.

### Workflow Sequence
1. **Gather** — Read `directives/01_gather_papers.md` → run `execution/gather_arxiv.py`
2. **Gather** — Read `directives/02_gather_blogs.md` → run `execution/gather_blogs.py`
3. **Summarize** — Read `directives/03_summarize.md` → run `execution/summarize.py`
4. **Draft** — Read `directives/04_generate_drafts.md` → run `execution/generate_drafts.py`
5. **Review** — Read `directives/05_review_approve.md` → run `execution/review_cli.py`
6. **Publish** — Read `directives/06_publish.md` → run publishing scripts (Phase 2, not yet built)

Or run the full pipeline: `python orchestrator.py run-all`

### Important Rules
- **Never post to social media without human approval**
- All intermediate data lives in `.tmp/` and can be regenerated
- API keys are in `.env` — never commit this file
- Scripts requiring the OpenAI API need `OPENAI_API_KEY` set in `.env`

## Operating Principles

**1. Check for tools first**
Before writing a script, check `execution/` per your directive. Only create new scripts if none exist.

**2. Self-anneal when things break**
- Read error message and stack trace
- Fix the script and test it again (unless it uses paid tokens/credits — check with user first)
- Update the directive with what you learned

**3. Update directives as you learn**
Directives are living documents. When you discover API constraints, better approaches, common errors — update the directive. But don't overwrite directives without asking unless told to.

## File Organization

- `.tmp/` — All intermediate files (raw data, summaries, drafts). Never commit, always regenerated.
- `execution/` — Python scripts (the deterministic tools)
- `directives/` — SOPs in Markdown (the instruction set)
- `.env` — Environment variables and API keys
- `orchestrator.py` — CLI entrypoint for running the pipeline
