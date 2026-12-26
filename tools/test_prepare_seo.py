import json
import os
import pathlib
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import prepare_seo

class ModificationDates(unittest.TestCase):
    def test_content_dates_do_not_change_on_shared_layout_commit(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            def git(*args, date=None):
                env = os.environ.copy()
                if date:
                    env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
                return subprocess.check_output(["git", *args], cwd=root, env=env, text=True).strip()
            git("init", "-q")
            git("config", "user.email", "test@example.invalid")
            git("config", "user.name", "Test")
            for file in ["_posts/a.md", "_posts/b.md", "index.md", "blog/index.md", "about.md", "opensource.md", "_layouts/default.html", "_data/contributions.json"]:
                path = root / file
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("---\\ncontent\\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "initial", date="2026-01-01T00:00:00+00:00")
            (root / "_layouts/default.html").write_text("changed layout", encoding="utf-8")
            git("add", "_layouts/default.html")
            git("commit", "-qm", "navigation", date="2026-01-02T00:00:00+00:00")
            (root / "_posts/a.md").write_text("---\\nrevised content\\n", encoding="utf-8")
            git("add", "_posts/a.md")
            git("commit", "-qm", "a content", date="2026-01-03T00:00:00+00:00")
            (root / "_data/contributions.json").write_text("new PR", encoding="utf-8")
            git("add", "_data/contributions.json")
            git("commit", "-qm", "PR content", date="2026-01-04T00:00:00+00:00")
            with patch.object(prepare_seo, "ROOT", root):
                prepare_seo.main()
            dates = json.loads((root / "_data/seo_dates.json").read_text())
            self.assertEqual(dates["_posts/a.md"][:10], "2026-01-03")
            self.assertNotIn("_posts/b.md", dates)  # no edits: use publication date from front matter
            self.assertEqual(dates["about.md"][:10], "2026-01-01")
            self.assertEqual(dates["blog/index.md"][:10], "2026-01-03")
            self.assertEqual(dates["index.md"][:10], "2026-01-04")
            self.assertEqual(dates["opensource.md"][:10], "2026-01-04")

if __name__ == "__main__":
    unittest.main()
