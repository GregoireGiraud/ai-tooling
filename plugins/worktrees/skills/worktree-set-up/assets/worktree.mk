## —— Worktrees ———————————————————————————————————————————————————————————————
# Public contract, copied into the repository with worktree.sh. See docs/worktrees.md.
# Environment recipes (worktree-env-*) are optional: without them, worktrees are Git-only.
WT_SCRIPT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))worktree.sh)
export WT_SCRIPT WT_BRANCH WT_PATH WT_FORCE WT_DRY_RUN
WT_RUN = @bash "$$WT_SCRIPT" "$(@:worktree-%=%)"

.PHONY: worktree-check worktree-advise worktree-create worktree-bootstrap worktree-up worktree-down worktree-rm worktree-list worktree-prune worktree-path
worktree-check: ## Worktree summary, read-only (used by the optional session hook)
	$(WT_RUN)
worktree-advise: ## FREE or BUSY: work in the main clone or create a worktree
	$(WT_RUN)
worktree-create: ## Create and bootstrap a worktree, no service started. WT_BRANCH=<branch>
	$(WT_RUN)
worktree-bootstrap: ## Bootstrap or repair a worktree. WT_BRANCH=<branch> or WT_PATH=<path>
	$(WT_RUN)
worktree-up: ## Start a bootstrapped worktree's environment. WT_BRANCH=<branch>
	$(WT_RUN)
worktree-down: ## Stop a worktree's environment, keep its data. WT_BRANCH=<branch>
	$(WT_RUN)
worktree-rm: ## Remove environment and worktree, keep the branch. WT_BRANCH=<branch> [WT_FORCE=1]
	$(WT_RUN)
worktree-list: ## List worktrees with MR state and prune verdict
	$(WT_RUN)
worktree-prune: ## Remove finished worktrees and their local branch. Preview: WT_DRY_RUN=1
	$(WT_RUN)
worktree-path: ## Print the existing or planned worktree path. WT_BRANCH=<branch>
	$(WT_RUN)

.PHONY: worktree-env-bootstrap worktree-env-up worktree-env-down worktree-env-rm worktree-env-busy
