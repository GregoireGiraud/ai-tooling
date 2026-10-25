"""Keep agent explanations separate from actionable GitLab review feedback."""

import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
REVIEW_FILTER = ROOT / "plugins/git-workflow/skills/glab/scripts/review-notes.jq"
MARKER = "**[Agent implementation note]** · Decision\n\nThe existing listener needs the ID."


class GlabReviewNotesTest(unittest.TestCase):
    def test_agent_note_becomes_context_when_a_person_replies(self):
        discussions = [
            self.discussion("agent-only", [self.note(1, MARKER)]),
            self.discussion(
                "mixed",
                [self.note(2, MARKER), self.note(3, "Why does the listener need it?")],
            ),
            self.discussion("ordinary", [self.note(4, "Please add a test.")]),
            self.discussion("quoted-marker", [self.note(5, f"I read this note:\n{MARKER}")]),
            self.discussion("system-only", [self.note(6, "Changed title", system=True)]),
            self.discussion("agent-standalone", [self.note(7, MARKER)], individual_note=True),
            self.discussion("human-standalone", [self.note(8, "Looks good.")], individual_note=True),
        ]

        result = subprocess.run(
            ["jq", "-f", str(REVIEW_FILTER)],
            input=json.dumps(discussions),
            text=True,
            capture_output=True,
            check=True,
        )
        review = json.loads(result.stdout)

        self.assertEqual(
            ["mixed", "ordinary", "quoted-marker"],
            [item["discussion_id"] for item in review["unresolved_discussions"]],
        )
        self.assertEqual(
            ["mixed", "ordinary", "quoted-marker", "human-standalone"],
            [item["discussion_id"] for item in review["all_feedback_discussions"]],
        )
        self.assertEqual(["8"], [item["note_id"] for item in review["non_threaded_notes"]])
        self.assertEqual(
            ["1", "2", "7"],
            [item["note_id"] for item in review["agent_implementation_notes"]],
        )
        mixed = review["unresolved_discussions"][0]
        self.assertEqual("src/Listener.php", mixed["path"])
        self.assertEqual(42, mixed["line"])
        self.assertEqual("agent_implementation_note", mixed["notes"][0]["origin"])
        self.assertEqual("review_feedback", mixed["notes"][1]["origin"])
        self.assertEqual("GregoireGiraud", mixed["notes"][0]["author"])
        self.assertEqual("GregoireGiraud", mixed["notes"][1]["author"])

    def test_reply_in_resolved_agent_thread_remains_available_in_all_scope(self):
        agent = self.note(1, MARKER)
        agent["resolved"] = True
        reply = self.note(2, "Please explain the constraint.")
        reply["resolvable"] = False
        discussions = [self.discussion("resolved-reply", [agent, reply])]

        result = subprocess.run(
            ["jq", "-f", str(REVIEW_FILTER)],
            input=json.dumps(discussions),
            text=True,
            capture_output=True,
            check=True,
        )
        review = json.loads(result.stdout)

        self.assertEqual([], review["unresolved_discussions"])
        self.assertEqual("resolved-reply", review["resolved_discussions"][0]["discussion_id"])
        self.assertEqual("resolved-reply", review["resolved_agent_reply_discussions"][0]["discussion_id"])
        self.assertEqual("resolved-reply", review["all_feedback_discussions"][0]["discussion_id"])

    @staticmethod
    def discussion(identifier, notes, individual_note=False):
        return {"id": identifier, "individual_note": individual_note, "notes": notes}

    @staticmethod
    def note(identifier, body, system=False):
        return {
            "id": identifier,
            "author": {"username": "GregoireGiraud"},
            "system": system,
            "resolvable": not system,
            "resolved": False,
            "body": body,
            "position": {"new_path": "src/Listener.php", "new_line": 42},
        }


if __name__ == "__main__":
    unittest.main()
