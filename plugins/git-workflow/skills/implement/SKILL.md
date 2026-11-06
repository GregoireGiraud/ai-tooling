---
name: implement
description: "Implement an agreed plan, ticket, or scoped change through local validation, independent review, and GitLab MR delivery. Use for requests such as 'implement this plan' or 'implement this ticket', including after plan mode. Planning-only requests stay in planning."
compatibility: "Requires subagents, mattpocock-skills:code-review, Git, and GitLab access for MR delivery."
---

# Implement

Deliver one scoped change as one merge request. Commit, push, and MR creation are the default
outcome unless the user requests local-only work. Follow the target repository's language and
Git policies.

## 1. Establish the contract

Use the latest agreed plan and user decisions. Fetch a supplied ticket through the repository's
tracker tools and state its title. Clarify only unresolved decisions or material contradictions
with the current implementation. Record the starting branch, review base, and pre-existing
changes; preserve unrelated work. Confirm the review dependency is available before editing.

When active feedback rules apply and `feedback:feedback-preflight` is available, invoke it.
Reuse a planning preflight while its rules and target remain applicable. The `feedback` plugin
is optional: if its absence prevents an expected check, report that check as not performed.
An explicitly requested preflight requires the skill before implementation begins; report how
to install `feedback@ai-tooling` through the current client when it is missing.

## 2. Implement and validate

Implement the agreed scope, using relevant domain skills when their contracts apply. Use
`documentation:documentation` when the change may affect existing documentation or introduce
a durable contract worth recording.

As noteworthy choices or unexpected constraints arise, retain a brief record of what was chosen
and the evidence for it. Pass that record to `git-workflow:mr-implementation-notes` after MR
delivery; do not reconstruct an unsupported rationale at the end.

Add or update behavior tests appropriate to the change; use TDD when useful or requested.
Run focused checks during implementation and the repository's required local checks before
delivery. Report unavailable checks and their blockers accurately.

## 3. Review before committing

Invoke `mattpocock-skills:code-review` for its Standards and Spec subagent reviews. Give the
reviewers the agreed plan or ticket, relevant repository conventions and feedback rules,
validation results, and exact task paths. Explicitly override its committed-diff and tracker
discovery defaults with this review context:

> The work is not committed. Review the task's committed and uncommitted changes using
> `git diff <review-base> -- <task-paths>`, which includes staged and unstaged tracked changes.
> List untracked task files with `git ls-files --others --exclude-standard -- <task-paths>`
> and read their contents too. The supplied plan or ticket is the spec; use the existing tracker
> tools if needed. No Matt Pocock tracker setup is required. Review in read-only mode.

Address demonstrated bugs, unmet requirements, applicable convention violations, and
maintainability regressions. Treat broader design improvements as suggestions. Evaluate
findings against evidence, rerun checks affected by fixes, and have the reviewers recheck
corrected findings before delivery.

## 4. Deliver

Invoke `git-workflow:branch-commit-and-create-pr` with the task paths, optional ticket,
target branch, and validation results. If the task branch already has an open MR, use
`git-workflow:git-commit` to add a new commit and push to that branch, reusing the MR.
Amend or force-push only on explicit request. Respect a request for local-only work.

When an MR exists, invoke `git-workflow:mr-implementation-notes` to prepare selective private
notes on its final diff. Report their draft IDs and locations; zero notes is normal. Respect
local-only work by omitting the GitLab note step.

Finish when the MR and any selected private notes are created or updated and its URL is
returned, with a concise summary of the change and local validation. CI monitoring belongs
to the subsequent human review; do not poll CI. Report an exact blocker if delivery fails.
