---
name: branch-commit-and-create-pr
description: "Handle git workflow after code changes are ready: choose or derive a branch, stage files, create a conventional commit, push, and open a merge request. Supports optional ticket references from Linear, Jira, GitLab, or other trackers."
argument-hint: "Optional ticket id or feature request context"
---

# Branch, Commit, and Create PR

Use this skill when code changes are complete and ready to be submitted as a merge request.

The normal workflow uses a ticket or issue reference when one is available. A missing ticket is an explicit supported exception: derive a concise branch name from the change, omit any ticket reference from the commit, and continue without issue-tracker lookups or comments.

## Workflow

### 1. Inspect and understand the changes

- Check the current branch, remotes, and worktree status.
- Stop if the worktree is clean; never create an empty commit.
- Identify all changed files related to the requested work.
- If unrelated changes would be included and cannot be separated safely, ask which files to stage.

### 2. Resolve the branch name

- With a ticket or issue id, use its lowercase form as the branch name (`PROJ-123` becomes `proj-123`).
- Without a ticket, derive a concise lowercase kebab-case branch name from the change, such as `remove-linear-mcp` or `update-auth-config`.
- If the derived name is ambiguous, choose the most specific reasonable name; ask only when proceeding would risk staging the wrong work.
- If the branch already exists locally, switch to it.
- If it exists only on the remote, check it out as a tracking branch.
- Otherwise create it from the current branch.

### 3. Stage and commit

- Stage all and only the files in scope.
- Generate a conventional commit subject from the staged diff.
- With a ticket, use `<type>(scope): #TICKET-ID <description>`.
- Without a ticket, use `<type>(scope): <description>`.
- Do not require or attempt to fetch an issue from a specific tracker. Ticket systems are optional and may be Linear, Jira, GitLab, or another provider.

### 4. Push and create the merge request

Execute the Git and GitLab commands directly. Do not present the commands for approval and do not ask the user to validate routine commands.

Use the available remote, preferring `origin`, and push with upstream configuration:

```bash
git checkout -b branch-name
git add path/to/file1 path/to/file2
git commit -m "<conventional commit subject>"
git push -u origin branch-name
glab mr create --fill --web
```

Never force-push unless explicitly requested. If a command fails, report the exact failing step and error while preserving the branch and any commit already created.

### 5. Rebase when needed

After pushing, compare the branch with the repository base branch, normally `origin/develop` or the detected default branch. Rebase automatically when the base has advanced and the branch is not based on it, then push the rebased branch normally when possible. If conflicts occur, stop, report the affected files, and do not create the merge request until they are resolved.

If the merge request is created by `glab mr create --fill --web`, do not perform issue-tracker comments or status updates. The workflow is complete after the merge request is opened.

## Examples

- `Use branch-commit-and-create-pr for PROJ-123`
- `I finished the settings cleanup, now use branch-commit-and-create-pr`
- `Push my changes for remove-linear-mcp`

## Related Skills

- **`rebase`**: Sync the current branch with the base branch and handle conflicts.
- **`amend-and-force-push`**: Amend an existing pushed commit and force-push it.
