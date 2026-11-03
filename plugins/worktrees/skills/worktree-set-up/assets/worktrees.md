# Worktrees

This repository provides the `make worktree-*` targets and their local helpers. The worktrees plugin, its skills, and its hook are optional. The commands below need GNU Make, Bash 4+, Git 2.31+, Python 3.9+, and the tools the project declares. Docker is needed only if its environment uses it.

## Start a task

From the repository, run `make worktree-advise` before the first edit. `FREE` means work in the main clone; `BUSY` means work is detected there. Unless your task is that work, leave the main clone untouched and create a worktree:

```bash
make worktree-create WT_BRANCH=feat/example
make worktree-path WT_BRANCH=feat/example
make worktree-up WT_BRANCH=feat/example
```

Edit and run tests from the printed path, with the project's usual commands. Starting services and running tests are separate steps; without needed services, starting does nothing. The verdict is advice, not a reservation between sessions.

Creation reuses the local branch, tracks `origin/<branch>` when it exists, or starts from `WT_BASE`. The main clone keeps its checkout; Git references are shared. Bootstrap may copy dependencies and ignored files according to the project's recipes. Use `make worktree-bootstrap WT_BRANCH=...` to repair, or `WT_PATH=<path>` to adopt a worktree created by another tool. A failed bootstrap blocks `worktree-up` until a new success.

## Available commands

| Command                                 | Effect                                                    |
| --------------------------------------- | --------------------------------------------------------- |
| `make worktree-check`                   | Read-only summary, also used by the optional session hook |
| `make worktree-advise`                  | Advice about the main clone, no reservation               |
| `make worktree-create WT_BRANCH=...`    | Create and bootstrap without starting services            |
| `make worktree-bootstrap WT_BRANCH=...` | Bootstrap or repair a linked worktree                     |
| `make worktree-up WT_BRANCH=...`        | Start its environment after a valid bootstrap             |
| `make worktree-down WT_BRANCH=...`      | Stop services, keep data                                  |
| `make worktree-rm WT_BRANCH=...`        | Remove environment and worktree, keep the branch          |
| `make worktree-list`                    | Inventory, MR state, and reasons to keep                  |
| `make worktree-prune WT_DRY_RUN=1`      | Read-only preview of the cleanup                          |
| `make worktree-path WT_BRANCH=...`      | Existing or planned path, nothing created                 |

Commands on an existing worktree also accept `WT_PATH=<path>`. `WT_FORCE=1` explicitly allows `worktree-rm` to discard uncommitted changes. Locked worktrees stay protected.

## Finish a task

Commit, push, and open the MR from the worktree, then keep it for review. Removal and cleanup are the user's decisions: `make worktree-prune` removes finished work with its local branches. The `WT_DRY_RUN=1` preview uses existing local references; the real cleanup fetches first and stops if that fails.

Cleanup keeps worktrees that are dirty, outside the managed folder, on a detached HEAD, or holding commits absent from the finished MR. Without usable MR data, it requires a deleted remote branch and a HEAD already merged into the base, so a squash may need a manual removal. Stashes are shared by every worktree of the repository.

## Location and sessions

`WT_HOME`, a personal variable, defaults to `~/worktrees`. Each folder lives under `<repository>/<normalized-branch>-<digest>`. The versioned `.worktree.conf` sets the project's base, limit, and patterns. The Makefile and its helpers ship with the repository and refer to no plugin cache.

From a workspace that is not a Git repository, pick the owning repository and use `make -C <repository> ...`. A change across two repositories needs two branches and two worktrees. From a worktree, the targets find the main clone for its recipes and configuration. Make the folders reachable by the IDE and the agent, and keep access to shared instructions when worktrees live outside the workspace.

With the plugin, the hook summarizes equipped repositories at session start and the skill guides the calls. Without it, follow this guide; commands and guarantees stay the same.
