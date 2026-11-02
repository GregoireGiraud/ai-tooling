---
name: worktree
description: Decide between the main clone and a Git worktree, then create, use, and clean worktrees that each run a private Docker stack. Use before the first edit of a task in a worktree-ready repository (one with a `.worktree.conf`), when a session hook reports worktrees, or when the user asks for a worktree.
---

# Worktree

Run [`scripts/worktree.sh`](scripts/worktree.sh) by its absolute path, with `-C <any folder of the repository>`. It resolves the main clone itself and drives every worktree from there, through the project's `worktree-*` Make targets. Without a `.worktree.conf`, the repository is not worktree-ready: stop and propose the `worktree-set-up` skill.

## Decide once per task

Before the first edit of a task, run `worktree.sh advise` once. Your own edits make the clone look busy afterwards, so the first verdict holds for the whole task.

- **FREE**: work in the main clone. No worktree.
- **BUSY**: someone else's work lives there (uncommitted files, recent commits or checkouts, tests running). Unless your task _is_ that work, leave the main clone exactly as it is (no edit, stash, checkout, or reset) and create a worktree.

When the user names a branch or a worktree, use it and skip the verdict.

## Create

`worktree.sh create <branch>`, with the branch named as the project's branching workflow would name it. The worktree is created on that branch: reuses the local branch, else tracks `origin/<branch>`, else starts from `WT_BASE`. Bootstrap copies what Git ignores and isolates the Docker stack; no container starts. When it refuses (limit reached, pattern mismatch, existing folder), report its message to the user rather than working around it.

A worktree holds the whole repository: code, docs, and CI changes all go there.

## Work in it

- Your shell starts elsewhere: use absolute paths under the worktree and `cd` into it in every command.
- Plain `make` and `docker compose` act on the worktree's private stack. Targets that rebuild images or start the dev server are main-clone-only.
- `worktree.sh up <branch>` before running tests or QA; documentation or Git-only tasks need no stack.
- Commit, push, and open the MR from inside the worktree with the usual workflow. The branch already exists.
- `git stash` is shared by every worktree of the repository: commit instead.

A worktree reported as **not bootstrapped** (created by another tool, or a failed bootstrap) has no isolation: run `worktree.sh bootstrap <branch>` before any Docker command there.

## Finish

After the MR is open, keep the worktree: the review may ask for changes. Tell the user it stays until the MR is merged or closed. Removing is the user's call: they run `worktree.sh prune` (`--dry-run` first) or `worktree.sh rm <branch>`. Run either only when the user asks.

## Commands

| Command                       | Effect                                                                                  |
| ----------------------------- | --------------------------------------------------------------------------------------- |
| `advise`                      | FREE or BUSY verdict for the main clone                                                 |
| `create <branch>`             | Add and bootstrap a worktree under `$WT_HOME/<repository>/`; refuses beyond `WT_MAX`    |
| `bootstrap <branch\|path>`    | Re-run the project bootstrap: repair, or adopt a worktree created by another tool       |
| `up` / `down <branch\|path>`  | Start the private stack / remove its containers, keeping volumes                        |
| `rm <branch\|path> [--force]` | Remove containers, volumes, and worktree; the branch stays. Refuses uncommitted changes |
| `list`                        | Last commit, MR state, prune verdict, and bootstrap state of every linked worktree      |
| `prune [--dry-run]`           | Fetch, then remove managed worktrees whose work is done, and their local branches       |
| `path <branch>`               | Print the worktree path                                                                 |
| `check`                       | One-line summary used by the session hook                                               |

A worktree is **prunable** when it sits under `$WT_HOME/<repository>/`, has no uncommitted change, and either its MR is merged or closed with `HEAD` equal to the MR's last commit (read through `glab` when available), or, without MR data, its remote branch is deleted and `HEAD` is merged into the base. Everything else is kept and listed with the reason.

## Limits

No dev server, browser, or end-to-end tests in a worktree: its stack has no published ports or hostname. One branch cannot be checked out in two worktrees.
