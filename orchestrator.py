"""Orchestrator CLI for the AI/ML Content Pipeline."""

import argparse
import subprocess
import sys
from pathlib import Path

EXECUTION_DIR = Path(__file__).resolve().parent / "execution"


def run_script(script_name, extra_args=None):
    """Run an execution script, forwarding extra CLI args."""
    script_path = EXECUTION_DIR / script_name
    cmd = [sys.executable, str(script_path)]
    if extra_args:
        cmd.extend(extra_args)

    print(f"\n>>> Running {script_name}...")
    result = subprocess.run(cmd, cwd=str(EXECUTION_DIR))
    if result.returncode != 0:
        print(f">>> {script_name} failed with exit code {result.returncode}")
        sys.exit(result.returncode)
    print(f">>> {script_name} completed.\n")


def cmd_gather(args):
    extra = []
    if args.days_back:
        extra.extend(["--days-back", str(args.days_back)])
    run_script("gather_arxiv.py", extra)
    run_script("gather_blogs.py", extra)


def cmd_summarize(args):
    extra = []
    if args.date:
        extra.extend(["--date", args.date])
    if args.top_n:
        extra.extend(["--top-n", str(args.top_n)])
    run_script("summarize.py", extra)


def cmd_draft(args):
    extra = []
    if args.date:
        extra.extend(["--date", args.date])
    run_script("generate_drafts.py", extra)


def cmd_review(args):
    extra = []
    if args.date:
        extra.extend(["--date", args.date])
    run_script("review_cli.py", extra)


def cmd_save(args):
    extra = []
    if args.date:
        extra.extend(["--date", args.date])
    run_script("save_to_db.py", extra)


def cmd_export(args):
    extra = []
    if args.all:
        extra.append("--all")
    else:
        extra.extend(["--status", args.status or "ready"])
    run_script("export_posts.py", extra)


def cmd_queue(args):
    run_script("browse_queue.py", args.queue_args)


def cmd_run_all(args):
    cmd_gather(args)
    cmd_summarize(args)
    cmd_draft(args)
    cmd_review(args)
    cmd_save(args)


def main():
    parser = argparse.ArgumentParser(
        description="AI/ML Content Pipeline Orchestrator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python orchestrator.py gather              Fetch arXiv papers + blog posts
  python orchestrator.py summarize           Summarize today's gathered content
  python orchestrator.py draft               Generate social media drafts
  python orchestrator.py review              Review and approve drafts
  python orchestrator.py run-all             Run the full pipeline
  python orchestrator.py run-all --days-back 5
  python orchestrator.py save                Save approved drafts to post queue DB
  python orchestrator.py queue list          List all queued posts
  python orchestrator.py queue show 1        Show full details of post #1
  python orchestrator.py queue mark 1 ready  Mark post #1 as ready to publish
  python orchestrator.py export              Export 'ready' posts as copy-paste .txt files
  python orchestrator.py export --all        Export all queued + ready posts
        """,
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Shared args
    for name, func in [
        ("gather", cmd_gather),
        ("summarize", cmd_summarize),
        ("draft", cmd_draft),
        ("review", cmd_review),
        ("save", cmd_save),
        ("export", cmd_export),
        ("run-all", cmd_run_all),
    ]:
        sp = subparsers.add_parser(name)
        sp.set_defaults(func=func)
        sp.add_argument("--date", type=str, default=None, help="Target date (YYYY-MM-DD)")

    # Export-specific
    subparsers.choices["export"].add_argument("--status", choices=["queued", "ready"], default=None)
    subparsers.choices["export"].add_argument("--all", action="store_true")

    # Queue command (passes args through to browse_queue.py)
    sp_queue = subparsers.add_parser("queue", help="Browse and manage post queue")
    sp_queue.set_defaults(func=cmd_queue, queue_args=[])
    sp_queue.add_argument("queue_args", nargs="*", help="Arguments for browse_queue.py (e.g. list, show 1, mark 1 ready)")

    # Gather-specific
    subparsers.choices["gather"].add_argument("--days-back", type=int, default=None)
    subparsers.choices["run-all"].add_argument("--days-back", type=int, default=None)

    # Summarize-specific
    subparsers.choices["summarize"].add_argument("--top-n", type=int, default=None)
    subparsers.choices["run-all"].add_argument("--top-n", type=int, default=None)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
