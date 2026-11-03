# Public contract copied into the repository with worktree.sh.
# Each environment hook is optional: empty hooks implement a Git-only workflow.
WT_SCRIPT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))worktree.sh)
export WT_SCRIPT WT_BRANCH WT_PATH FORCE DRY_RUN

.PHONY: worktree-check worktree-advise worktree-create worktree-bootstrap worktree-up worktree-down worktree-rm worktree-list worktree-prune worktree-path
worktree-check worktree-advise worktree-create worktree-bootstrap worktree-up worktree-down worktree-rm worktree-list worktree-prune worktree-path:
	@bash "$$WT_SCRIPT" "$(@:worktree-%=%)"

.PHONY: worktree-env-bootstrap worktree-env-up worktree-env-down worktree-env-rm worktree-env-busy
