# Keep implementation and Git delivery in one plugin

Git Workflow had accumulated ticket creation, implementation, Git operations, and retained review
feedback. We keep implementation and private implementation notes with Git delivery, `glab`, and
the shared session hook in `git-workflow`, while extracting the six review and feedback skills to
`feedback` and ticket creation to `ticketing`. A separate implementation plugin would require Git
Workflow for its normal delivery, making installation more fragmented without an independent use.

Feedback keeps retrieval, correction, and knowledge retention together. Its remote operations
require the loaded `git-workflow:glab` capability and code corrections also require
`git-workflow:amend-and-force-push`; local triage and rules work independently. Capability checks
precede dependent actions, shared scripts stay in Git Workflow, and their paths come from the
loaded skill rather than another plugin's cache layout. This avoids script duplication and a new
cross-client installer. Ticketing uses the available tracker tool without requiring Git Workflow.

The migration changes skill namespaces, not the existing `.git-workflow-feedback/` storage or its
IDs. The installation guide owns the invocation mapping and prerequisite commands. `merge-ready-prs`
is removed because it is unused; the three client hook adapters remain in Git Workflow.
