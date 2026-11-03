# Compose selection for linked worktrees. Include it in every Makefile that runs docker compose:
# the root one, or each component Makefile in a split repository.
# A missing generated overlay fails closed instead of reaching the main clone's project.
WT_COMPOSE_BASE ?= compose.yaml
WT_COMPOSE_OVERLAY ?= compose.worktree.yaml
ifeq ($(shell [ "$$(git rev-parse --absolute-git-dir 2>/dev/null)" != "$$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" ] && echo linked),linked)
override export COMPOSE_FILE := $(WT_COMPOSE_BASE):$(WT_COMPOSE_OVERLAY)
override export COMPOSE_PROJECT_NAME :=
endif
