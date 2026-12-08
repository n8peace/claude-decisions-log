"""Behavior tests for the SessionStart hook and decision finder."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


PLUGIN = Path(__file__).resolve().parents[1]
EXAMPLE = PLUGIN / "examples" / "DECISIONS.md"
WRAPPER = PLUGIN / "scripts" / "decisions-context.sh"
FINDER = PLUGIN / "scripts" / "decisions_find.py"


class DecisionScriptsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base / "project"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        shutil.copyfile(EXAMPLE, self.repo / "DECISIONS.md")

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.repo), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    def hook(self, cwd=None, **env):
        variables = os.environ.copy()
        variables.update(DECISIONS_TODAY="2026-12-08", **env)
        return subprocess.run(
            ["sh", str(WRAPPER)],
            cwd=cwd or self.repo,
            env=variables,
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    def finder(self, *words):
        return subprocess.run(
            ["python3", "-I", str(FINDER), *words],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    def test_hook_shows_count_waiting_and_only_recent_rows(self):
        output = self.hook()
        self.assertIn("6 rows", output)
        self.assertIn("decisions_find.py", output)
        self.assertIn("## Waiting on the owner", output)
        self.assertIn("| Pick the holiday cookie photo |", output)
        self.assertIn("| Choose the first email subject |", output)
        for number in ("D106", "D105", "D104"):
            self.assertEqual(output.count(number), 1)
        for number in ("D103", "D102", "D101"):
            self.assertNotIn(number, output)

    def test_hook_output_is_capped(self):
        rows = "\n".join(
            f'| D{number} | 2026-12-08 | "A choice" | Decision {number} with long details ' + "x" * 160 + " | Why | Active |"
            for number in range(500, 400, -1)
        )
        (self.repo / "DECISIONS.md").write_text(
            "# Decisions\n\n## Waiting on a teammate\n\n" + "pending item\n" * 400 + "\n" + rows,
            encoding="utf-8",
        )
        output = self.hook()
        self.assertEqual(len(output), 6000)
        self.assertIn("100 rows", output)
        self.assertIn("### Last 3 days", output)

    def test_owner_label_and_days_window(self):
        output = self.hook(DECISIONS_OWNER="a teammate", DECISIONS_DAYS="0")
        self.assertIn("Before asking a teammate", output)
        self.assertIn("### Last 0 days", output)
        self.assertIn("D106", output)
        self.assertNotIn("D105", output)

    def test_hook_is_silent_outside_git_repo_or_without_file(self):
        self.assertEqual(self.hook(cwd=self.base), "")
        (self.repo / "DECISIONS.md").unlink()
        self.assertEqual(self.hook(), "")

    def test_origin_main_wins_over_dirty_local_file(self):
        self.git("add", "DECISIONS.md")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture", "commit", "-qm", "fixture")
        bare = self.base / "remote.git"
        subprocess.run(
            ["git", "clone", "-q", "--bare", str(self.repo), str(bare)],
            check=True,
            capture_output=True,
        )
        self.git("remote", "add", "origin", str(bare))
        self.git("fetch", "-q", "origin", "main")
        (self.repo / "DECISIONS.md").write_text(
            '| D999 | 2026-12-08 | "Ignore this" | Dirty local choice | Why | Active |\n',
            encoding="utf-8",
        )
        output = self.hook()
        self.assertIn("origin/main, 6 rows", output)
        self.assertIn("D106", output)
        self.assertNotIn("D999", output)

    def test_finder_ranks_word_prefix_hits_and_reads_archive(self):
        (self.repo / "DECISIONS-archive.md").write_text(
            '| D080 | 2026-08-01 | "Offer cake before launch" | Launch cake sample packs. | Why | Active |\n',
            encoding="utf-8",
        )
        output = self.finder("cak", "samp")
        self.assertTrue(output.startswith("D080 2026-08-01 (2/2)"))
        self.assertIn("D104 2026-12-05 (1/2)", output)
        self.assertIn('their words: "Offer cake before launch"', output)
        self.assertIn("status: Active", output)


if __name__ == "__main__":
    unittest.main()
