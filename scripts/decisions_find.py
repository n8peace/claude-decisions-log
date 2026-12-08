#!/usr/bin/env python3
"""Find decisions by topic words in a project's decision files."""

from pathlib import Path
import re
import subprocess
import sys


ROW = re.compile(r"^\| D\d+ ")


def read_decisions(root, name):
    for ref in ("origin/main", "origin/master"):
        result = subprocess.run(
            ["git", "-C", str(root), "show", f"{ref}:{name}"],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            return result.stdout
    try:
        return (root / name).read_text(encoding="utf-8")
    except OSError:
        return ""


def main():
    words = [word.lower() for word in sys.argv[1:] if len(word) > 2]
    if not words:
        sys.exit("give one or more topic words, e.g. launch cake")

    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True
    )
    root = Path(result.stdout.strip() or ".")
    scored = []
    for name in ("DECISIONS.md", "DECISIONS-archive.md"):
        for line in read_decisions(root, name).splitlines():
            if not ROW.match(line):
                continue
            lower = line.lower()
            hits = sum(bool(re.search(r"\b" + re.escape(word), lower)) for word in words)
            if hits:
                scored.append((hits, line))
    scored.sort(key=lambda item: -item[0])

    if not scored:
        print("no matching decisions")
        return
    for hits, line in scored[:8]:
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if len(cells) < 5:
            continue
        number, date, their_words, decision = cells[:4]
        status = cells[-1]
        print(f"{number} {date} ({hits}/{len(words)}): {decision[:220]}")
        print(f"    their words: {their_words[:160]}")
        print(f"    status: {status[:160]}")


if __name__ == "__main__":
    main()
