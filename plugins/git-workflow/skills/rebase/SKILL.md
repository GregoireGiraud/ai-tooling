---
name: rebase
description: "Fetch, rebase current branch onto origin/develop (or detected base), and handle conflicts automatically. Use when: you need to sync your branch with the latest base branch, or as part of amend-and-force-push workflow."
argument-hint: "Optional base branch name (defaults to origin/develop)"
---

# Rebase

Use this skill to fetch the latest changes and rebase your current branch onto the base branch (typically `origin/develop`). Automatically attempts to resolve merge conflicts when possible.

This skill handles the rebase workflow:

- Fetch latest changes from remote
- Auto-detect or accept the base branch to rebase onto
- Check if already rebased (skip if no new commits on base)
- Perform the rebase
- Attempt automatic conflict resolution if conflicts occur
- On unresolvable conflicts, abort and hand back to user
- Force-push with lease to update remote branch after successful rebase

**Important**: Use this skill before creating PRs or after amending commits to ensure your branch is up-to-date with the base branch.

## Outcomes

By the end of this workflow, the agent should have:

- fetched latest changes from remote
- verified current branch exists and is pushed
- rebased current branch onto base branch
- resolved any conflicts (automatically if possible)
- force-pushed to remote with `--force-with-lease` if a PR already exists (otherwise use normal push & create pr with /glab)

## When to Use

- You want to sync your branch with the latest base branch changes
- You've amended a commit and need to ensure you're rebased before force-pushing
- Before creating a PR/MR to minimize merge conflicts
- After a review iteration to incorporate base branch changes
- Part of the `amend-and-force-push` or `branch-commit-and-create-pr` workflows

## Inputs

Optional input:

- Base branch name (defaults to `origin/develop`)
- If not provided, auto-detects `origin/develop` as the target

## Clarify First If Needed

If the user invokes this skill with ambiguous context, ask for clarification before proceeding:

Ask for:

1. The base branch to rebase onto (if not `origin/develop`)
2. Confirmation to proceed (especially if already rebased)

## Workflow

### 1. Detect Current Branch

Automatically detect the current branch:

```bash
git rev-parse --abbrev-ref HEAD
```

If detached HEAD:

- stop and tell the user to checkout a proper branch
- do not proceed

### 2. Fetch Latest Changes

Fetch all remote updates:

```bash
git fetch origin
```

If fetch fails:

- surface the error
- stop and ask user to check network/remote configuration

### 3. Check If Already Rebased

Compare current branch with base:

```bash
git log --oneline origin/develop..HEAD
```

If already rebased (no new commits on base):

- inform user that branch is already up-to-date
- offer to skip or proceed anyway
- if user skips, exit successfully

### 4. Initiate Rebase

Start rebasing onto the base branch:

```bash
git rebase origin/develop
```

### 5. Handle Conflicts

If rebase encounters conflicts:

**Attempt Automatic Resolution**:

- Use `git diff --name-only --diff-filter=U` to list conflicted files
- For each file, analyze the conflict markers
- Attempt to apply common resolution patterns (prefer incoming changes, resolve simple formatting, etc.)
- Mark resolved files with `git add <file>`

**If Automatic Resolution Works**:

- Continue rebase: `git rebase --continue`
- Return to step 4 until rebase completes

**If Unresolvable**:

- Abort the rebase: `git rebase --abort`
- Tell the user exactly which files had unresolvable conflicts and why
- Suggest manual resolution
- Stop and hand back to user

Common unresolvable patterns:

- Complex business logic conflicts in the same lines
- Tests that changed semantically but not textually
- Files deleted on one side, modified on the other (require intent confirmation)

### 6. Verify Rebase Success

After rebase completes:

```bash
git log --oneline -n 3
```

Show user the new commit history to verify rebase is correct.

### 7. Force-Push to Remote

Push the rebased branch with safety:

```bash
git push --force-with-lease
```

If `--force-with-lease` rejected:

- tell user the remote branch has diverged
- suggest investigating before retrying

### 8. Confirm Completion

Inform user that the branch is now synced and pushed.

## Decision Points

### Detached HEAD

- detect and stop immediately
- tell user to checkout a proper branch first
- do not proceed

### No Changes to Rebase

- if branch is already rebased on base, skip rebase
- ask user if they still want to proceed
- if yes, continue anyway; if no, exit successfully

### Base Branch Ambiguity

- if user doesn't specify base branch, default to `origin/develop`
- warn if `origin/develop` doesn't exist
- ask user to clarify base branch

### Fetch Failure

- surface exact error
- stop before attempting rebase
- tell user to check network and remote configuration

### Unresolvable Conflicts

- abort rebase immediately on first unresolvable conflict
- show user the conflicted files
- provide exact conflict markers or analysis if helpful
- tell user to resolve manually and retry, or continue without rebase

### Already on Latest

- if no commits on base since last common ancestor, inform user
- optionally skip to save time

## Completion Checklist

- [ ] Current branch detected and valid
- [ ] Latest changes fetched from remote
- [ ] Base branch identified (or defaulted to `origin/develop`)
- [ ] Rebase initiated
- [ ] Conflicts resolved (automatically or user confirmed)
- [ ] Rebase completed successfully
- [ ] Branch force-pushed to remote
- [ ] User informed of completion

## Example Prompts

- `Use rebase to sync my branch with develop`
- `Fetch and rebase onto origin/develop`
- `Rebase my current branch`
- `Rebase onto origin/main` (with custom base)

## Related Skills

- **`amend-and-force-push`**: Performs amend, then optionally calls rebase to sync before force-pushing
- **`branch-commit-and-create-pr`**: Creates branches and commits, then optionally calls rebase to sync before PR creation
- **`git-commit`**: For creating new commits (use rebase after to sync)

## Integration Points

Both `amend-and-force-push` and `branch-commit-and-create-pr` can reference this skill:

- After amending or initial commit, both should check if rebase is needed
- Prompt user: "Your branch is not rebased on origin/develop. Would you like to rebase now?"
- If user says yes, invoke this rebase skill
- If user says no, proceed with force-push as-is
