#!/usr/bin/env python3
"""Print a compact decision reminder for a Claude Code SessionStart hook."""

import datetime
import os
from pathlib import Path
import re
import subprocess
import sys


ROW = re.compile(r"^\| D\d+ ")


def read_decisions(root):
    for ref in ("origin/main", "origin/master"):
        result = subprocess.run(
            ["git", "-C", str(root), "show", f"{ref}:DECISIONS.md"],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            return result.stdout, ref
    try:
        return (root / "DECISIONS.md").read_text(encoding="utf-8"), "local"
    except OSError:
        return "", ""


def recent_rows(rows, cutoff):
    for line in rows:
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if len(cells) >= 4 and cells[1] >= cutoff:
            yield f"{cells[0]} {cells[1][5:]}: {cells[3][:140]}"


def main(root):
    document, source = read_decisions(root)
    if not document:
        return

    rows = [line for line in document.splitlines() if ROW.match(line)]
    owner = os.environ.get("DECISIONS_OWNER") or "the owner"
    try:
        days = max(0, int(os.environ.get("DECISIONS_DAYS", "3")))
    except ValueError:
        days = 3
    try:
        today = datetime.date.fromisoformat(os.environ["DECISIONS_TODAY"])
    except (KeyError, ValueError):
        today = datetime.date.today()
    cutoff = (today - datetime.timedelta(days=days)).isoformat()

    finder = Path(__file__).with_name("decisions_find.py")
    output = [
        f"## Decisions (DECISIONS.md from {source}, {len(rows)} rows). A row wins over any plan.",
        f"Before asking {owner} or planning a change, run:",
        f'  python3 -I "{finder}" <topic words>',
        f"Add a row with {owner}'s exact words when they decide.",
        "",
    ]
    waiting = re.search(r"^## Waiting on.*?(?=^## |\Z)", document, re.M | re.S)
    if waiting:
        output.extend((waiting.group(0).strip()[:2500], ""))
    output.append(f"### Last {days} days (short; run the finder for full rows)")
    output.extend(recent_rows(rows, cutoff))
    sys.stdout.write("\n".join(output)[:6000])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
