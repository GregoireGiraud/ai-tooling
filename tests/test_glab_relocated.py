"""Exercise shared GitLab scripts from independently installed Feedback and Git Workflow."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
DISCUSSION_ID = "a" * 40


class RelocatedGlabTest(unittest.TestCase):
    def test_snapshot_and_reply_from_an_unrelated_feedback_installation(self):
        with tempfile.TemporaryDirectory(prefix="separate plugin roots ") as directory:
            root = Path(directory)
            git_plugin = root / "git cache" / "git-workflow"
            feedback_plugin = root / "another client" / "feedback"
            shutil.copytree(ROOT / "plugins/git-workflow", git_plugin, symlinks=True)
            shutil.copytree(ROOT / "plugins/feedback", feedback_plugin, symlinks=True)
            scripts = git_plugin / "skills/glab/scripts"
            repository = root / "target repository"
            subprocess.run(["git", "init", "-q", "-b", "main", str(repository)], check=True)
            subprocess.run(
                ["git", "-C", str(repository), "remote", "add", "origin", "https://gitlab.example/group/project.git"],
                check=True,
            )
            state = root / "discussion.json"
            state.write_text(json.dumps({
                "id": DISCUSSION_ID,
                "individual_note": False,
                "notes": [{
                    "id": 1, "author": {"username": "reviewer"}, "system": False,
                    "resolvable": True, "resolved": False, "body": "Please explain this choice.",
                }],
            }))
            log = root / "calls.jsonl"
            fake_bin = root / "bin"
            fake_bin.mkdir()
            glab = fake_bin / "glab"
            glab.write_text("""#!/usr/bin/env python3
import json, os, pathlib, sys
args = sys.argv[1:]
if args == ['--version']:
    print('glab 1.123.0')
    raise SystemExit(0)
assert args[:3] == ['api', '--hostname', 'gitlab.example'], args
with open(os.environ['FAKE_GLAB_LOG'], 'a') as output:
    output.write(json.dumps(args) + '\\n')
state = pathlib.Path(os.environ['FAKE_GLAB_STATE'])
discussion = json.loads(state.read_text())
endpoint = args[-1]
assert endpoint.startswith('projects/group%2Fproject/merge_requests/12'), endpoint
if endpoint.endswith('/notes'):
    assert args[args.index('--method') + 1] == 'POST', args
    body = args[args.index('--raw-field') + 1].removeprefix('body=')
    note = {'id': 2, 'author': {'username': 'author'}, 'system': False,
            'resolvable': False, 'resolved': False, 'body': body}
    discussion['notes'].append(note)
    state.write_text(json.dumps(discussion))
    print(json.dumps(note))
elif '/discussions/' in endpoint:
    assert '--method' not in args, args
    print(json.dumps(discussion))
elif endpoint.endswith('/discussions?per_page=100'):
    print(json.dumps([discussion]))
else:
    assert endpoint.endswith('/merge_requests/12'), endpoint
    print(json.dumps({'iid': 12, 'title': 'Task', 'state': 'opened', 'draft': False,
                      'source_branch': 'task', 'target_branch': 'main', 'sha': 'b' * 40,
                      'updated_at': '2026-11-06T00:00:00Z', 'head_pipeline': None,
                      'web_url': 'https://gitlab.example/group/project/-/merge_requests/12'}))
""")
            glab.chmod(0o755)
            environment = dict(
                os.environ,
                PATH=str(fake_bin) + os.pathsep + os.environ["PATH"],
                XDG_CACHE_HOME=str(root / "cache"),
                FAKE_GLAB_STATE=str(state),
                FAKE_GLAB_LOG=str(log),
            )

            def run(script, *arguments):
                result = subprocess.run(
                    ["bash", str(scripts / script), str(repository), "12", *arguments],
                    cwd=feedback_plugin / "skills/get-mr-comments",
                    env=environment, text=True, capture_output=True, check=False,
                )
                self.assertEqual(0, result.returncode, result.stderr)
                return json.loads(result.stdout)

            snapshot = run("mr-snapshot.sh")
            self.assertEqual(1, snapshot["unresolved_discussions"])
            self.assertFalse(snapshot["reused_cache"])
            review = json.loads(Path(snapshot["files"]["review"]).read_text())
            self.assertEqual(DISCUSSION_ID, review["unresolved_discussions"][0]["discussion_id"])
            self.assertTrue(run("mr-snapshot.sh")["reused_cache"])

            reply = root / "reply.md"
            reply.write_text("The existing listener needs this ID.\n\nLiteral `code` and $values.\n")
            outcome = run("mr-reply.sh", DISCUSSION_ID, str(reply))
            self.assertTrue(outcome["reply_present"])
            self.assertFalse(outcome["resolved"])
            saved = json.loads(state.read_text())
            self.assertEqual(reply.read_text().rstrip("\n"), saved["notes"][-1]["body"])
            self.assertEqual(2, len(saved["notes"]))
            refreshed = run("mr-snapshot.sh", "--refresh")
            review = json.loads(Path(refreshed["files"]["review"]).read_text())
            self.assertEqual(2, len(review["unresolved_discussions"][0]["notes"]))
            self.assertNotIn('"PUT"', log.read_text())


if __name__ == "__main__":
    unittest.main()
