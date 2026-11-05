---
name: worktree
description: Choose between the main clone and a Git worktree, then use the repository's `make worktree-*` targets to create, bootstrap, start, list, and clean worktrees. Use before the first edit of a task in a repository with a `.worktree.conf`, after a worktree summary from the session hook, or when the user asks for a worktree.
---

# Worktree

Use the repository's `make worktree-*` targets and its instructions, usually `docs/worktrees.md`. They work without this skill and without the plugin. Their implementation belongs to the repository and may use Docker, native tools, or Git alone. Reply in the user's language.

## Choose the checkout

From a workspace, first identify the repository that owns the task. Run `make -C <repository> worktree-advise` once, before the first edit:

- `FREE`: work in the main clone.
- `BUSY`: work is detected there. Unless the task _is_ that work, leave the main clone as it is and create a worktree.

The verdict is advice, not a reservation. The task's own edits make the clone look busy afterwards: keep the first verdict. When the user names a branch or a worktree, follow that choice.

Without the contract, propose `worktree-set-up` or the repository's own set-up instructions. This skill does not create missing targets.

## Create and work

1. `make -C <main> worktree-create WT_BRANCH=<branch>`, named as the project's branching workflow names it. Report refusals (limit, pattern, existing folder) to the user rather than working around them.
2. `make -C <main> worktree-path WT_BRANCH=<branch>` gives the folder. Use it, with absolute paths, in every edit and check command.
3. For a worktree created by another tool, or after a failed bootstrap: `make -C <main> worktree-bootstrap WT_PATH=<path>`. Wait for success before starting its environment.
4. When services are needed, `make -C <main> worktree-up WT_BRANCH=<branch>`, then the usual test targets from inside the worktree. A documentation task may need no service.
5. Commit, push, and open the MR from the worktree. The branch already exists; stashes are shared by every worktree of the repository, so commit instead.

The usual test targets must select the worktree's files and resources. When that is not demonstrated, follow the repository guide before running anything that could reach the main clone.

## Finish

After the MR is open, keep the worktree for review changes. Removal is the user's decision: `make worktree-prune WT_DRY_RUN=1` previews, `make worktree-rm WT_BRANCH=<branch>` removes one worktree, and `make worktree-prune` cleans finished work by the repository's rules. Run them only when the user asks for removal or cleanup.

The hook runs `make worktree-check` then `make worktree-advise` to report state and checkout advice.
Its advice is a snapshot: rerun `worktree-advise` before starting a new task. Neither command reserves
a checkout or creates anything.
