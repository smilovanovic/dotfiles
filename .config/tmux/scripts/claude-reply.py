#!/usr/bin/env python3
"""Print a Claude Code reply straight from the session transcript.

The transcript holds the raw markdown Claude produced, before the TUI wrapped
it to the pane width, so this is a lossless copy — no reflow guesswork.

    claude-reply.py --cwd /some/project      # last reply
    claude-reply.py -n 3                     # third reply from the end
    claude-reply.py --list                   # index + first line of each reply
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path.home() / ".claude" / "projects"


def project_dir(cwd):
    """Claude Code encodes a project path by turning / and . into -."""
    encoded = ROOT / str(Path(cwd).resolve()).replace("/", "-").replace(".", "-")
    return encoded if encoded.is_dir() else None


def newest_transcript(cwd):
    directory = project_dir(cwd)
    candidates = sorted(
        (directory or ROOT).rglob("*.jsonl"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return candidates[0] if candidates else None


def replies(path):
    """Assistant turns, oldest first. Consecutive text blocks are one turn."""
    turns, current = [], []

    def close():
        if current:
            turns.append("\n\n".join(current))
            current.clear()

    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if entry.get("isSidechain"):        # subagent chatter, not the reply
                continue

            kind = entry.get("type")
            content = (entry.get("message") or {}).get("content")
            if isinstance(content, str):
                blocks = [{"type": "text", "text": content}]
            elif isinstance(content, list):
                blocks = [b for b in content if isinstance(b, dict)]
            else:
                blocks = []

            text = "\n".join(
                b.get("text", "") for b in blocks if b.get("type") == "text"
            ).strip()

            if kind == "assistant":
                if text:
                    current.append(text)
            elif kind == "user" and text:
                close()                          # a real prompt ends the turn

    close()
    return turns


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cwd", default=".")
    parser.add_argument("-n", "--index", type=int, default=1,
                        help="how far back to go, 1 = most recent")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()

    path = newest_transcript(args.cwd)
    if not path:
        sys.exit(f"no Claude Code transcript found for {args.cwd}")

    turns = replies(path)
    if not turns:
        sys.exit(f"no assistant replies in {path}")

    if args.list:
        for i, turn in enumerate(reversed(turns), 1):
            print(f"{i:3}  {turn.splitlines()[0][:100]}")
        return

    if not 1 <= args.index <= len(turns):
        sys.exit(f"only {len(turns)} replies in {path.name}")
    print(turns[-args.index])


if __name__ == "__main__":
    main()
