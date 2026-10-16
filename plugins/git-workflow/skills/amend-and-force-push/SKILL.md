---
name: amend-and-force-push
description: "Amend the current commit with staged changes and force-push to update a pushed branch. Use when: you're on a pushed branch, have made local changes, and want to update the remote commit while keeping a single commit history (e.g., during review iterations)."
argument-hint: "Optional list of specific files to stage (or leave empty to auto-detect)"
---

# Amend and Force-Push

Use this skill when you're on an already-pushed branch and want to amend the current commit with new changes, then force-push to update the remote branch while maintaining a single commit history.

This skill handles the amendment workflow:

- Verify you're on a pushed branch
- Check that local changes exist and are relevant to the branch
- Stage modified files intelligently
- Amend the current commit (preserving message and history)
- Force-push with safety (`--force-with-lease`) to update the remote branch

**Important**: This workflow is for **single-commit branches only**. Use during code review iterations or when building on a previous commit. Do not use on shared branches with multiple commits.

## Outcomes

By the end of this workflow, the agent should have:

- confirmed the current branch exists on the remote
- verified local changes are staged and relevant to the branch
- amended the HEAD commit with new changes
- force-pushed to the remote branch with `--force-with-lease`

## When to Use

- You're on a branch that already exists on the remote (pushed previously)
- You've made additional local changes that belong in the same commit
- You want to update the remote commit without creating a new one
- Common scenarios: code review feedback, fixing test failures, minor improvements to an already-open PR
- You have uncommitted or unstaged changes in the working tree

## Inputs

Optional input:

- Specific file paths to stage (if you want to be selective)
- If not provided, auto-detects modified files

## Clarify First If Needed

If the user invokes this skill without context or with ambiguous conditions, ask for clarification before doing any Git operations.

Ask for clarification if:

1. The current branch doesn't exist on the remote (haven't pushed yet)
2. The working tree is clean (no changes to commit)
3. There are unstaged changes unrelated to the current branch scope
4. Multiple commits exist on the branch (warn that this is for single-commit branches)

## Workflow

### 1. Detect Current Branch

Automatically detect the current branch:

```bash
git rev-parse --abbrev-ref HEAD
```

If detached HEAD or no upstream:

- stop and tell the user to check out a proper branch
- do not proceed with amend/push

### 2. Verify Branch is Pushed

Check that the current branch exists on the remote:

```bash
git rev-parse --verify origin/$(git rev-parse --abbrev-ref HEAD)
```

If branch doesn't exist on remote:

- stop and tell the user the branch hasn't been pushed yet
- suggest the user push first or use `branch-commit-and-create-pr` workflow instead

### 3. Check if Already Rebased on Base Branch

Before amending, verify if the branch is already rebased on `origin/develop`:

```bash
git fetch origin
git log --oneline origin/develop..HEAD
```

If branch has new commits on base since last rebase:

- inform user that branch is not rebased
- offer option: "Your branch is not rebased on origin/develop. Would you like to rebase now?"
- if user says yes, invoke the `rebase` skill and return to this step after successful rebase
- if user says no, proceed with amend (rebase can be done after if needed)

### 4. Verify Local Changes Exist

Check that there are uncommitted or untracked changes:

```bash
git status --porcelain
```

If working tree is clean:

- stop and tell the user there are no changes to amend
- do not create empty amendments

### 5. Show Proposed Changes

Display what will be staged and amended:

```bash
git status
git diff --stat
```

Ask the user to confirm the changes are relevant to the current branch and commit scope.

### 6. Present Complete Workflow as Single Command

Once all verifications pass, present **all remaining operations as a single chained bash command** using `&&`.

**Command pattern** (substitute file paths):

```bash
git -C "$repo_dir" add path/to/file1 path/to/file2 && \
git -C "$repo_dir" commit --amend --no-edit --no-verify && \
git -C "$repo_dir" push --force-with-lease
```

**Presentation**: Show this complete command to the user **before executing any step**. Ask for approval to proceed with the entire chain at once.

**Rules**:

- always use `--force-with-lease` instead of `--force` for safety (prevents overwriting others' changes)
- always use `--no-verify` to skip pre-commit hooks (you likely verified before pushing originally)
- always use `--no-edit` to keep the message; without it git opens an editor and the agent's terminal hangs. To change the message, use `-m "<message>"` (or `-F <file>` for a body) instead
- run every command with `git -C <absolute repo path>` so the workspace root or another repository is never targeted
- only proceed after user approves the single command
- if specific files were not provided, auto-detect from `git status`

### 7. Execute Upon User Approval

After user approval of the single bash command, execute it in the terminal.

If any step fails:

- surface the exact error
- identify which step failed
- preserve the working tree and staged changes
- provide guidance on recovering or retrying

Common failure scenarios:

- **`--force-with-lease` rejected**: Another developer pushed to the remote branch. Sync first with `git pull --rebase`.
- **Merge conflicts during amend**: Unlikely but possible if base branch changed. Abort with `git merge --abort` and rebase interactively.

### 8. Post-Amend Rebase Offer

After successful force-push, offer to rebase if not already done:

- if you skipped rebase in step 3, ask: "Would you like to rebase on origin/develop now to stay synced?"
- if user says yes, invoke the `rebase` skill
- if user says no, workflow is complete

### 9. Confirm Success

After all operations complete:

- confirm the remote branch has been updated
- user can navigate to the MR/PR to verify changes appear

## Decision Points

### Detached HEAD

- stop immediately
- tell the user to checkout a proper branch first
- do not proceed

### Branch Not Pushed Yet

- detect and stop before any modifications
- tell the user the branch needs to be pushed first
- suggest using `branch-commit-and-create-pr` for first-time pushes

### Working Tree is Clean

- check that `git status --porcelain` returns content
- if empty, stop and tell the user no changes exist to amend
- never create empty amendments

### Multiple Commits on Branch

- warn if the branch has more than 1 commit
- ask user to confirm they want to amend the tip commit only
- only single-commit branches are recommended for this workflow

### Unrelated Changes

- inspect staged changes
- if changes appear unrelated to the branch scope, ask for clarification before proceeding
- never amend unrelated work into a commit

### Force-Push Safety

- always use `--force-with-lease` instead of bare `--force`
- if `--force-with-lease` is rejected, the remote branch has diverged
- tell the user to investigate and sync before retrying

## Completion Checklist

- [ ] Current branch detected and valid (not detached HEAD)
- [ ] Branch exists on remote (upstream verified)
- [ ] Local changes verified and staged
- [ ] Proposed changes shown and user confirmed relevance
- [ ] Single bash command presented for approval
- [ ] Command executed successfully
- [ ] Remote branch updated with amended commit

## Example Prompts

- `Amend my current branch with these changes`
- `Use amend-and-force-push to update my PR with review feedback`
- `I fixed the test failure, now amend and force-push`
- `Update the remote commit with these refinements`

## Related Skills

- **`rebase`**: Fetch, rebase current branch onto origin/develop, handle conflicts. Called by this skill to sync before/after amending.
- **`branch-commit-and-create-pr`**: For creating new branches, commits, and opening PRs
- **`git-commit`**: For creating new commits (not amendments)
