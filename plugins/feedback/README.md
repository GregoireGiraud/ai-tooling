# Feedback

**Version: 0.1.0** | [ai-tooling marketplace](../..)

Read and address review feedback, then retain user-validated engineering practices.

| Name                                                     | Type  | Description                                                  |
| -------------------------------------------------------- | ----- | ------------------------------------------------------------ |
| [get-mr-comments](skills/get-mr-comments/SKILL.md)       | Skill | Retrieve exact human review threads and stable IDs           |
| [address-mr-review](skills/address-mr-review/SKILL.md)   | Skill | Assess feedback and apply authorized corrections and replies |
| [feedback-inbox](skills/feedback-inbox/SKILL.md)         | Skill | Preserve supplied review evidence and outcomes locally       |
| [feedback-chronicle](skills/feedback-chronicle/SKILL.md) | Skill | Collect history or triage an existing inbox                  |
| [feedback-record](skills/feedback-record/SKILL.md)       | Skill | Apply user-validated rule and evidence changes               |
| [feedback-preflight](skills/feedback-preflight/SKILL.md) | Skill | Check a plan or diff against selected active rules           |

## Dependencies by operation

Local capture, triage, rule recording, and preflight need no Git Workflow installation. They use
the existing `.git-workflow-feedback/` store and its explicit links; installing this plugin does
not rename or migrate that data. Chronicle stays explicitly invoked, and Inbox stays an internal
helper available to calling workflows.

Before reading GitLab or collecting MR history, load the installed `git-workflow:glab` skill.
Before a code correction, also require `git-workflow:amend-and-force-push`. Missing capabilities
stop the dependent operation before code changes and produce an installation instruction.
The glab skill owns CLI version and authentication guidance and the shared, tested scripts.
Call its scripts from the absolute directory of that loaded skill, even when plugin installation
roots are unrelated. No GitLab script or cache path is copied into Feedback.

Install Git Workflow through the client you use, then enable it and start a new session:

```bash
codex plugin add git-workflow@ai-tooling
# Or, for Copilot:
copilot plugin install git-workflow@ai-tooling
# Or, for Claude Code:
claude plugin install git-workflow@ai-tooling
```

Use only the command for the current client. Installing Feedback does not install Git Workflow
automatically. See [installation and migration](../../README.md#git-workflow-migration).

## History

### v0.1.0

- Extract the six review and feedback skills from Git Workflow.
- Keep local knowledge workflows independent, with capability checks for remote operations.
- Preserve the detailed review and Chronicle procedures while clarifying dependencies and execution boundaries.
