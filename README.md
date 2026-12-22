# claude-decisions-log

**A Claude Code plugin that reminds your agent what you already decided, so it's less likely to ask again or undo it.** You keep decisions in one file, `DECISIONS.md`. The plugin shows Claude the last three days of decisions, plus anything waiting on you, every time a session starts, resumes, clears, or compacts, and gives it a way to search the older ones.

For anyone who works on a project across many Claude Code sessions.

## What it looks like

With the [example file](examples/DECISIONS.md) in place, Claude sees this at the start of a session:

```text
## Waiting on the owner

| Item | Owner | By date | Default |
| --- | --- | --- | --- |
| Pick the holiday cookie photo | the owner | 2026-12-10 | Use the plain product photo |
| Choose the first email subject | the owner | 2026-12-11 | Use "Fresh from the oven" |

### Last 3 days (short; run the finder for full rows)
D106 12-08: Price the starter pastry box at $12.
D105 12-07: Use blueberry blue for the bakery app logo.
D104 12-05: Launch cake preorders on Friday.
```

So when you ask "What price did we decide for the starter pastry box?", it answers "$12 (D106, 12-08)" without opening a file.

## Install

You need [Claude Code](https://code.claude.com/docs), git, and Python 3. Run these in Claude Code:

```text
/plugin marketplace add n8peace/claude-decisions-log
/plugin install decisions-log@decisions-log
```

## Start your log

1. In your project (it must be a git repository), create `DECISIONS.md` at the root:

   ```markdown
   # Decisions

   | # | Date | Their words | Decision | Why | Status |
   | --- | --- | --- | --- | --- | --- |
   | D1 | 2026-12-22 | "Keep it free." | The app has no paid tier. | Growth first | Active |

   ## Waiting on the owner

   | Item | Owner | By date | Default |
   | --- | --- | --- | --- |
   | Pick a logo color | the owner | 2026-12-29 | Blue |
   ```

2. Change the dates and rows to your own. Older decisions don't show at the start of a session, but Claude can search them.
3. Start a new Claude Code session and ask "What have we decided?"
4. Paste this into the project's `CLAUDE.md`, so Claude keeps the log for you:

   ```text
   Before asking about a previous choice, run the decisions finder with topic words. When the owner decides, add one newest-first row to DECISIONS.md with their exact words in quotes. Check the Waiting on table before planning dependent work.
   ```

If your repository is public, remember that `DECISIONS.md` is public too once you push it.

## Install without the plugin

Clone this repository. Then copy `scripts/decisions-context.sh`, `scripts/decisions_context.py`, and `scripts/decisions_find.py` into `.claude/decisions-log/scripts/` in each project. Add this hook to that project's `.claude/settings.json`:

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

Keep the newest decision first, with one row per choice. Use the columns `#`, `Date`, `Their words`, `Decision`, and `Status`. You can add others, such as `Why`. IDs begin with `D`, followed by digits. Dates use `YYYY-MM-DD`. Quote the owner's exact words in `Their words`.

Add a `## Waiting on <owner>` section with a table of open items, a by-date, and the default action. The hook accepts any heading that begins `## Waiting on`. If the file gets long, move older rows to `DECISIONS-archive.md` with the same columns. The finder searches both.

The hook reads `DECISIONS.md` from `origin/main`, then `origin/master`, then the local file. If the file is already on GitHub, new rows show up at the start of a session only after you push them to the default branch (and run `git fetch` on other computers). It shows the Waiting table and short rows from the last three days. Its output stays within 6000 characters.

## Find a decision yourself

Claude gets the full finder command at session start. To run it by hand, clone this repository, then from your project run:

```sh
python3 -I /path/to/claude-decisions-log/scripts/decisions_find.py cake launch
```

The finder checks both decision files using the same remote order. It ranks word-prefix matches and prints up to eight rows.

## Options

These are environment variables. Set them in your shell before you start Claude Code. `DECISIONS_OWNER` sets the owner label in the hook. Its default is `the owner`. `DECISIONS_DAYS` sets the recent-row window. Its default is `3`. `DECISIONS_TODAY=YYYY-MM-DD` overrides today's date for repeatable tests.

## Test

To try a local checkout, start Claude Code with `claude --plugin-dir /path/to/claude-decisions-log`. To run the tests:

```sh
python3 -m unittest discover -s tests
```

## Related

- [agent-skills](https://github.com/n8peace/agent-skills): 30 skills for Claude Code and other agents.
- [agent-playbook](https://github.com/n8peace/agent-playbook): short working rules to paste into `CLAUDE.md` or `AGENTS.md`.

Something unclear or broken? [Open an issue](https://github.com/n8peace/claude-decisions-log/issues).

## License

MIT. See [LICENSE](LICENSE).
