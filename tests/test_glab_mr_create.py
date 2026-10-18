"""Keep a failed GitLab lookup distinct from a missing branch."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CREATE_MR = ROOT / "plugins/git-workflow/skills/glab/scripts/mr-create.sh"


class GlabMrCreateTest(unittest.TestCase):
    def test_branch_lookup_failure_preserves_remote_uncertainty(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repository = root / "repo"
            subprocess.run(["git", "init", "-q", "-b", "main", str(repository)], check=True)
            subprocess.run(
                ["git", "-C", str(repository), "remote", "add", "origin", "https://gitlab.com/example/project.git"],
                check=True,
            )

            description = root / "description.md"
            description.write_text("A change.\n")
            fake_bin = root / "bin"
            fake_bin.mkdir()
            glab = fake_bin / "glab"
            glab.write_text(
                "#!/bin/sh\n"
                "if [ \"$1\" = '--version' ]; then printf 'glab 1.123.0\\n'; exit 0; fi\n"
                "printf 'network unavailable\\n' >&2\n"
                "exit 7\n"
            )
            glab.chmod(0o755)

            environment = dict(os.environ)
            environment["PATH"] = str(fake_bin) + os.pathsep + environment["PATH"]
            result = subprocess.run(
                ["bash", str(CREATE_MR), str(repository), "main", "Title", str(description), "--source", "feature"],
                text=True,
                capture_output=True,
                env=environment,
                check=False,
            )

            self.assertNotEqual(0, result.returncode)
            self.assertIn("cannot inspect branch 'feature' on GitLab", result.stderr)
            self.assertNotIn("is not on GitLab", result.stderr)


if __name__ == "__main__":
    unittest.main()
