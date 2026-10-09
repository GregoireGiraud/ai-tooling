"""Check the distributed hook contract without contacting GitLab."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "plugins/git-workflow/hooks/bash/git-repo-status.sh"


class GitRepoStatusHookTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def run_hook(self, cwd: Path, path: str | None = None) -> dict:
        environment = dict(os.environ)
        if path is not None:
            environment["PATH"] = path + os.pathsep + environment["PATH"]
        result = subprocess.run(
            ["bash", str(HOOK)],
            input=json.dumps({"cwd": str(cwd)}),
            text=True,
            capture_output=True,
            env=environment,
            cwd=self.root,
            timeout=15,
            check=True,
        )
        return json.loads(result.stdout)

    def init_repo(self, name: str) -> Path:
        repo = self.root / name
        subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
        return repo

    def test_non_repository_continues(self):
        self.assertEqual({"continue": True}, self.run_hook(self.root))

    def test_single_repository_emits_context(self):
        repo = self.init_repo("example")
        output = self.run_hook(repo)
        context = output["hookSpecificOutput"]["additionalContext"]
        self.assertEqual("SessionStart", output["hookSpecificOutput"]["hookEventName"])
        self.assertIn("1 repository detected.", context)
        self.assertIn("example is on branch main", context)

    def test_multiple_repositories_are_bounded(self):
        self.init_repo("first")
        self.init_repo("second")
        context = self.run_hook(self.root)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("2 sub-repositories detected.", context)

    def test_invalid_gitlab_response_is_reported(self):
        repo = self.init_repo("example")
        subprocess.run(["git", "-C", str(repo), "remote", "add", "origin", "https://gitlab.com/example/project.git"], check=True)
        fake_bin = self.root / "bin"
        fake_bin.mkdir()
        glab = fake_bin / "glab"
        glab.write_text("#!/bin/sh\nprintf 'invalid json\\n'\n")
        glab.chmod(0o755)
        context = self.run_hook(repo, str(fake_bin))["hookSpecificOutput"]["additionalContext"]
        self.assertIn("MR lookup unavailable (glab invalid response)", context)

    def test_slow_glab_lookup_within_timeout_succeeds(self):
        repo = self.init_repo("example")
        subprocess.run(["git", "-C", str(repo), "remote", "add", "origin", "https://gitlab.com/example/project.git"], check=True)
        fake_bin = self.root / "bin"
        fake_bin.mkdir()
        glab = fake_bin / "glab"
        glab.write_text("#!/bin/sh\nsleep 1.5\nprintf '[]\\n'\n")
        glab.chmod(0o755)
        context = self.run_hook(repo, str(fake_bin))["hookSpecificOutput"]["additionalContext"]
        self.assertIn("No MR opened", context)


if __name__ == "__main__":
    unittest.main()
