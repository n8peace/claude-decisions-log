# claude-decisions-log

This Claude Code plugin keeps project decisions visible after a session starts, resumes, clears, or compacts. It reads `DECISIONS.md` at the repository root and prints a short reminder. A finder searches older decisions by topic.

Decisions can get lost across sessions. The log keeps the owner's exact words beside each choice, so an agent can check a choice before asking again.

## Install

After this repository is hosted, replace `OWNER` with its GitHub owner and run these commands in Claude Code:

```text
/plugin marketplace add OWNER/claude-decisions-log
/plugin install decisions-log@decisions-log
```

To test a local checkout, start Claude Code with `claude --plugin-dir /path/to/claude-decisions-log`.

## Manual install

Copy `scripts/decisions-context.sh`, `scripts/decisions_context.py`, and `scripts/decisions_find.py` into `.claude/decisions-log/scripts/` in each project. Add this hook to that project's `.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "sh \"${CLAUDE_PROJECT_DIR}/.claude/decisions-log/scripts/decisions-context.sh\""
          }
        ]
      }
    ]
  }
}
```

## File format

Put `DECISIONS.md` at the repository root. Start from [the example](examples/DECISIONS.md). Keep the newest decision first, with one row per choice. Use columns `| # | Date | Their words | Decision | ... | Status |`. IDs begin with `D`, followed by digits. Dates use `YYYY-MM-DD`. Quote the owner's exact words in `Their words`.

Add a `## Waiting on <owner>` section with a table of open items, a by-date, and the default action. The hook accepts any heading that begins `## Waiting on`. Keep older decisions in `DECISIONS-archive.md` if needed.

The hook reads `DECISIONS.md` from `origin/main`, then `origin/master`, then the local file. It shows the Waiting table and short rows from the last three days. Its output stays within 6000 characters.

## Find a decision

From a project repository, run:

```sh
python3 -I /path/to/claude-decisions-log/scripts/decisions_find.py cake launch
```

The finder checks both decision files using the same remote order. It ranks word-prefix matches and prints up to eight rows.

## Options

`DECISIONS_OWNER` sets the owner label in the hook. Its default is `the owner`. `DECISIONS_DAYS` sets the recent-row window. Its default is `3`. `DECISIONS_TODAY=YYYY-MM-DD` overrides today's date for repeatable tests.

## For the agent

Paste this into a project's `CLAUDE.md`:

```text
Before asking about a previous choice, run the decisions finder with topic words. When the owner decides, add one newest-first row to DECISIONS.md with their exact words in quotes. Check the Waiting on table before planning dependent work.
```

## Test

```sh
python3 -m unittest discover -s tests
```
