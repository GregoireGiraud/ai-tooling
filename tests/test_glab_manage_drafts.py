"""Keep selected agent drafts separate from other pending review comments."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
MANAGE_DRAFTS = ROOT / "plugins/git-workflow/skills/mr-implementation-notes/scripts/manage-drafts.sh"


class GlabManageDraftsTest(unittest.TestCase):
    def test_publish_selected_agent_draft_leaves_other_drafts_pending(self):
        with self.fake_gitlab() as (repository, drafts, log, environment):
            result = subprocess.run(
                ["bash", str(MANAGE_DRAFTS), str(repository), "12", "publish", "1"],
                text=True,
                capture_output=True,
                env=environment,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual("publish 1\n", result.stdout)
            self.assertEqual([2, 3], [note["id"] for note in json.loads(drafts.read_text())])
            self.assertIn("draft_notes/1/publish", log.read_text())
            self.assertNotIn("bulk_publish", log.read_text())
            self.assertNotIn("draft_notes/2/publish", log.read_text())

    def test_rejects_unmarked_draft_before_any_mutation(self):
        with self.fake_gitlab() as (repository, drafts, log, environment):
            result = subprocess.run(
                ["bash", str(MANAGE_DRAFTS), str(repository), "12", "delete", "1", "2"],
                text=True,
                capture_output=True,
                env=environment,
                check=False,
            )

            self.assertNotEqual(0, result.returncode)
            self.assertIn("draft note 2 is missing or is not an agent implementation note", result.stderr)
            self.assertEqual([1, 2, 3], [note["id"] for note in json.loads(drafts.read_text())])
            self.assertNotIn("--method", log.read_text())

    def test_delete_selected_agent_draft_leaves_unselected_agent_draft(self):
        with self.fake_gitlab() as (repository, drafts, log, environment):
            result = subprocess.run(
                ["bash", str(MANAGE_DRAFTS), str(repository), "12", "delete", "3"],
                text=True,
                capture_output=True,
                env=environment,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual("delete 3\n", result.stdout)
            self.assertEqual([1, 2], [note["id"] for note in json.loads(drafts.read_text())])
            self.assertIn("--method DELETE", log.read_text())
            self.assertNotIn("draft_notes/1", log.read_text())

    def test_partial_failure_reports_the_completed_id(self):
        with self.fake_gitlab() as (repository, drafts, _log, environment):
            environment["FAKE_GLAB_FAIL_ID"] = "3"
            result = subprocess.run(
                ["bash", str(MANAGE_DRAFTS), str(repository), "12", "publish", "1", "3"],
                text=True,
                capture_output=True,
                env=environment,
                check=False,
            )

            self.assertNotEqual(0, result.returncode)
            self.assertEqual("publish 1\n", result.stdout)
            self.assertIn("publish failed for draft note 3", result.stderr)
            self.assertEqual([2, 3], [note["id"] for note in json.loads(drafts.read_text())])

    @staticmethod
    def fake_gitlab():
        class Context:
            def __enter__(self):
                self.directory = tempfile.TemporaryDirectory()
                root = Path(self.directory.name)
                repository = root / "repo"
                subprocess.run(["git", "init", "-q", "-b", "main", str(repository)], check=True)
                subprocess.run(
                    ["git", "-C", str(repository), "remote", "add", "origin", "https://gitlab.com/example/project.git"],
                    check=True,
                )
                drafts = root / "drafts.json"
                drafts.write_text(json.dumps([
                    {"id": 1, "note": "**[Agent implementation note]** · Decision\n\nReason."},
                    {"id": 2, "note": "My own review comment."},
                    {"id": 3, "note": "**[Agent implementation note]** · Constraint\n\nReason."},
                ]))
                log = root / "glab.log"
                log.write_text("")
                fake_bin = root / "bin"
                fake_bin.mkdir()
                glab = fake_bin / "glab"
                glab.write_text(
                    "#!/usr/bin/env python3\n"
                    "import json, os, pathlib, sys\n"
                    "args = sys.argv[1:]\n"
                    "if args == ['--version']:\n"
                    "    print('glab 1.123.0')\n"
                    "    sys.exit(0)\n"
                    "path = pathlib.Path(os.environ['FAKE_GLAB_DRAFTS'])\n"
                    "with pathlib.Path(os.environ['FAKE_GLAB_LOG']).open('a') as output:\n"
                    "    output.write(' '.join(args) + '\\n')\n"
                    "notes = json.loads(path.read_text())\n"
                    "endpoint = args[-1]\n"
                    "if endpoint.endswith('draft_notes?per_page=100'):\n"
                    "    print(json.dumps(notes))\n"
                    "elif '--method' in args:\n"
                    "    note_id = int(endpoint.split('/draft_notes/')[1].split('/')[0])\n"
                    "    if os.environ.get('FAKE_GLAB_FAIL_ID') == str(note_id):\n"
                    "        sys.exit(1)\n"
                    "    notes = [note for note in notes if note['id'] != note_id]\n"
                    "    path.write_text(json.dumps(notes))\n"
                    "    print('{}')\n"
                    "else:\n"
                    "    sys.exit(1)\n"
                )
                glab.chmod(0o755)
                environment = dict(os.environ)
                environment["PATH"] = str(fake_bin) + os.pathsep + environment["PATH"]
                environment["FAKE_GLAB_DRAFTS"] = str(drafts)
                environment["FAKE_GLAB_LOG"] = str(log)
                return repository, drafts, log, environment

            def __exit__(self, exc_type, exc_value, traceback):
                self.directory.cleanup()

        return Context()


if __name__ == "__main__":
    unittest.main()
