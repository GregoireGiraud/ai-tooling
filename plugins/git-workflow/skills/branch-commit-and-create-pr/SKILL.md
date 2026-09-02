---
name: branch-commit-and-create-pr
description: "Handle git workflow after code changes are ready: checkout branch, stage files, commit, push, and create merge request. Supports optional ticket references from Linear, Jira, GitLab, or other trackers."
argument-hint: "Optional ticket id or feature request context"
---

# Branch, Commit, and Create PR

Use this skill when code changes are already complete and ready to be submitted as a merge request.

The normal workflow uses a ticket or issue reference when one is available. If no ticket exists, this is a supported exception: derive a concise branch name from the change, omit the ticket reference from the commit, and continue without issue-tracker lookups or comments.

This skill handles the pure git workflow:

- Create/checkout a branch named after the ticket or issue id, when one exists
- Stage changed files intelligently
- Generate and apply a conventional commit, optionally with a ticket reference
- Push the branch to the remote
- Open merge request creation in the browser

**Important**: Code implementation should be complete before invoking this skill. This skill does not modify code—it only orchestrates the git commit and PR workflow.

## Outcomes

By the end of this workflow, the agent should have:

- identified or confirmed the ticket when one exists
- created and checked out a branch named after the ticket or change
- staged the modified files for commit
- created a conventional commit, linked to a ticket when one exists
- pushed the branch to the git remote
- opened merge request creation in the browser with `glab mr create --fill --web`

## Single Bash Command for Entire Workflow

To keep the workflow atomic and easy to diagnose, execute the complete workflow as a single bash
command using `&&` to chain all operations together. Do not ask the user to validate routine
commands.

## When to Use

- Code changes are already complete and the user provides an issue reference or feature request context
- The user wants to finalize work by creating a branch, commit, and MR for already-completed changes
- The user has modified files and wants a clean git workflow from branch to PR creation

## Inputs

Preferred input:

- an optional ticket or issue id in the form `PROJ-123` or `proj-123`

Optional input:

- which files to stage (if not obvious from `git status`)
- whether to stop before push or before merge request creation

## Clarify First If Needed

If the user invokes this skill without a ticket id, derive a concise feature-based branch name and omit the ticket reference from the commit. Ask for clarification only when the branch name or files to stage are genuinely ambiguous.

Ask for:

1. the ticket or issue id, when one exists
2. confirmation that all code changes are complete
3. which files should be staged (if `git status` shows more than just ticket-related changes)

Normalize ticket ids for commit references:

- `proj-123` becomes `PROJ-123`

Branch names should use lowercase:

- `PROJ-123` becomes `proj-123`

## Workflow

### 1. Verify Code Changes Are Ready

Before creating the branch:

- check that files have been modified in the working tree
- verify the changes are related to the ticket scope
- do not proceed if the working tree is clean (no changes to commit)

### 2. Execute the Complete Workflow

Once code changes are verified and ready, execute the remaining operations as a single chained bash command using `&&`. Do not ask the user to validate routine commands.

1. Create and checkout the branch
2. Stage all modified files related to the requested work
3. Create a conventional commit, with an optional ticket reference
4. Push the branch with upstream configuration

**Command pattern without a ticket** (substitute `feature-name` and file paths):

```bash
git checkout -b feature-name && \
git add path/to/file1 path/to/file2 && \
git commit -m "<type>(scope): <description>" && \
git push -u origin feature-name
```

**Rules**:

- use the ticket id in lowercase for the branch when one exists; otherwise derive a concise kebab-case feature name
- if the branch already exists locally, use `git checkout branch-name` instead of `git checkout -b branch-name`
- if `origin` is not available, inspect `git remote -v` first and substitute the correct remote
- generate the conventional commit message from staged changes using `<type>(scope): <description>`, or `<type>(scope): #PROJ-123 <description>` (replacing `PROJ-123` with the actual normalized ticket id) when a ticket exists
- never force push unless explicitly requested

**Command pattern with a ticket** (for example, `PROJ-123`):

```bash
git checkout -b proj-123 && \
git add path/to/file1 path/to/file2 && \
git commit -m "<type>(scope): #PROJ-123 <description>" && \
git push -u origin proj-123
```

### 3-6. Execute the Workflow

Execute the workflow in the terminal without breaking it into separate routine approvals.

### 7. Post-Push Rebase

After successful push, check if the branch has new commits on the detected base branch since creation. If it is not rebased, ask whether to invoke the `rebase` skill before creating the MR. If conflicts occur, stop and report them.

### 8. Create Merge Request

After rebase decision (or skip), create the MR:

If the command fails at any point:

- surface the exact error
- identify which step failed
- keep the branch and any committed work intact
- provide guidance on the remaining manual steps

Do not perform issue-tracker comments or status updates. Tracker integrations are optional and must be configured separately by the user.

## Decision Points

### Missing Ticket Id

- derive a concise branch name from the requested change
- omit the ticket reference from the commit
- do not perform issue-tracker lookups

### Existing Branch

- if `proj-123` already exists locally, switch to it
- if it exists only on the remote, check it out as a tracking branch instead of creating a duplicate

### Dirty Working Tree

- inspect whether the existing changes are related to the requested work
- if unrelated changes would contaminate the work, ask the user how to proceed before branching or committing
- never discard user changes

### No Changes to Commit

- check that the working tree has modifications related to the ticket
- if working tree is clean, stop and tell the user to make changes first
- never create an empty commit

### Verification Scope

This skill does not run tests or verification. Code changes should be verified before invoking this skill.

### Push or MR Failure

- surface the exact command failure
- keep the branch and commit intact
- tell the user the remaining manual step or blocker

## Completion Checklist

- [ ] Ticket or issue reference handled when provided
- [ ] Branch created or reused with the normalized ticket id
- [ ] Modified files staged for commit
- [ ] Conventional commit created with a ticket reference when one exists
- [ ] Branch pushed with upstream configured
- [ ] Rebase handled when the branch is behind its base
- [ ] `glab mr create --fill --web` launched or exact blocker reported

## Example Prompts

- `Use branch-commit-and-create-pr for PROJ-123` (after I've made changes)
- `I finished the settings cleanup, now use branch-commit-and-create-pr`
- `Push my changes for remove-linear-mcp` (will branch, commit, push, and create PR)

## Workflow Sequence

New integration with rebase:

1. Create and commit changes
2. Push branch
3. **Offer rebase** — user can sync with latest `origin/develop` before MR
4. Create MR

This ensures new PRs/MRs are up-to-date and less likely to have merge conflicts.

## Related Skills

- **`rebase`**: Fetch, rebase current branch onto origin/develop, handle conflicts. Offered as an optional step before MR creation.
- **`amend-and-force-push`**: For amending existing commits and force-pushing.
