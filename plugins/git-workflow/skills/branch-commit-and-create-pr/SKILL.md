---
name: branch-commit-and-create-pr
description: "Handle git workflow after code changes are ready: checkout branch, stage files, commit with ticket reference, push, and create merge request. Use when: code changes are complete for a Linear ticket like PROJ-123, and you need to branch, commit, push, and open a GitLab MR."
argument-hint: "Linear ticket id or feature request context"
---

# Branch, Commit, and Create PR

Use this skill when code changes are already complete and ready to be submitted as a merge request tied to a Linear ticket.

This skill handles the pure git workflow:
- Create/checkout a branch named after the Linear ticket id
- Stage changed files intelligently
- Generate and apply a conventional commit with ticket reference
- Push the branch to the remote
- Open merge request creation in the browser

**Important**: Code implementation should be complete before invoking this skill. This skill does not modify code—it only orchestrates the git commit and PR workflow.

## Outcomes

By the end of this workflow, the agent should have:
- identified or confirmed the Linear ticket
- created and checked out a branch named after the ticket id
- staged the modified files for commit
- created a conventional commit linked to the ticket
- pushed the branch to the git remote
- opened merge request creation in the browser with `glab mr create --fill --web`

## Single Bash Command for Entire Workflow

To maximize efficiency and minimize approval steps, deliver the entire workflow as a **single bash command** using `&&` to chain all operations together. This allows the user to validate and approve the complete workflow at once, rather than approving multiple sequential steps.

**Implementation requirement**: When presenting the final workflow to the user, combine all git operations and merge request creation into one command string. Do not execute commands one-by-one—present them all at once for user approval.

## When to Use

- Code changes are already complete and the user provides a Linear ticket id such as `PROJ-123` or `proj-123`
- The user wants to finalize work by creating a branch, commit, and MR for already-completed changes
- The user has modified files and wants a clean git workflow from branch to PR creation

## Inputs

Preferred input:
- a Linear ticket id in the form `PROJ-123` or `proj-123`

Optional input:
- which files to stage (if not obvious from `git status`)
- whether to stop before push or before merge request creation

## Clarify First If Needed

If the user invokes this skill without a ticket id or with ambiguous context, use the ask-questions tool before doing any git operations.

Ask for:
1. the Linear ticket id
2. confirmation that all code changes are complete
3. which files should be staged (if `git status` shows more than just ticket-related changes)

Normalize ticket ids to uppercase for external systems and branch naming:
- `proj-123` becomes `PROJ-123`

Branch names should use lowercase:
- `PROJ-123` becomes `proj-123`

## Workflow

### 1. Fetch the Linear Issue

Use Linear MCP to retrieve the issue details (if not already fetched).

Required actions:
- fetch the issue by id
- read the title, description, status, project, and labels

If the ticket cannot be fetched:
- stop and tell the user exactly what failed
- ask for a corrected ticket id or access confirmation

### 2. Verify Code Changes Are Ready

Before creating the branch:
- check that files have been modified in the working tree
- verify the changes are related to the ticket scope
- do not proceed if the working tree is clean (no changes to commit)

### 3. Present Complete Workflow as Single Command

Once code changes are verified and ready, present **all remaining operations as a single chained bash command** using `&&`. This single command should:
1. Create and checkout the branch
2. Stage all modified files related to the ticket
3. Create a conventional commit with ticket reference
4. Push the branch with upstream configuration
5. Trigger merge request creation

**Command pattern** (substitute `proj-123` with actual ticket id and file paths):

```bash
git checkout -b proj-123 && \
git add path/to/file1 path/to/file2 && \
git commit -m "<type>(scope): #PROJ-123 <description>" && \
git push -u origin proj-123
```

**Presentation**: Show this complete command to the user **before executing any step**. Ask for approval to proceed with the entire chain at once.

**Rules**:
- use the ticket id (lowercase for branch)
- if the branch already exists locally, use `git checkout proj-123` instead of `git checkout -b proj-123`
- if `origin` is not available, inspect `git remote -v` first and substitute the correct remote
- generate the conventional commit message from staged changes using the pattern: `<type>(scope): #TICKET-ID <description>`
- never force push unless explicitly requested
- only proceed after user approves the single command

### 4-7. Execute Upon User Approval

After user approval of the single bash command, execute it in the terminal. Do not break it into separate approvals for each step.

### 8. Post-Push Rebase Offer

After successful push, offer to rebase before creating the MR:
- check if branch has new commits on `origin/develop` since creation
- if yes, ask: "Your branch is not rebased on origin/develop. Would you like to rebase now before creating the MR?"
- if user says yes, invoke the `rebase` skill
- if user says no (or already rebased), proceed to MR creation

### 9. Create Merge Request

After rebase decision (or skip), create the MR:

If the command fails at any point:
- surface the exact error
- identify which step failed
- keep the branch and any committed work intact
- provide guidance on the remaining manual steps

### 10. Close the Loop in Linear

If the complete workflow succeeds (branch is pushed, rebased if needed, and merge request is created), add a concise Linear comment summarizing:
- what was implemented
- the key files touched
- verification performed
- any follow-up items or open questions

Do not overwrite the original issue description.

## Decision Points

### Missing Ticket Id

- ask for the ticket id
- do not create a branch or commit before the ticket is known

### Existing Branch

- if `proj-123` already exists locally, switch to it
- if it exists only on the remote, check it out as a tracking branch instead of creating a duplicate

### Dirty Working Tree

- inspect whether the existing changes are related to the requested ticket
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
- do not add the Linear outcome comment
- tell the user the remaining manual step or blocker

## Completion Checklist

- [ ] Linear issue fetched and understood
- [ ] Branch created or reused with the normalized ticket id
- [ ] Modified files staged for commit
- [ ] Conventional commit created with ticket reference in the subject
- [ ] Branch pushed with upstream configured
- [ ] Rebase offered and handled (user choice: rebase now or skip)
- [ ] `glab mr create --fill --web` launched or exact blocker reported
- [ ] Concise Linear outcome comment added only after push, rebase, and MR creation all succeeded

## Example Prompts

- `Use branch-commit-and-create-pr for PROJ-123` (after I've made changes)
- `I finished PROJ-123, now use branch-commit-and-create-pr to submit the MR`
- `Push my changes for proj-123` (will branch, commit, push, and create PR)

## Workflow Sequence

New integration with rebase:
1. Create and commit changes
2. Push branch
3. **Offer rebase** — user can sync with latest `origin/develop` before MR
4. Create MR

This ensures new PRs/MRs are up-to-date and less likely to have merge conflicts.

## Related Skills

- **`rebase`**: Fetch, rebase current branch onto origin/develop, handle conflicts. Offered as optional step before MR creation.
- **`amend-and-force-push`**: For amending existing commits and force-pushing.
