# Compose selection for linked worktrees. Include it in every Makefile that runs docker compose:
# the root one, or each component Makefile in a split repository.
# Bootstrap renders the overlay as compose.override.yaml, which Compose loads by itself: a bare
# `docker compose` typed in the worktree reaches its private project too. Make recipes also get an
# explicit COMPOSE_FILE, so an inherited selection is ignored and a missing overlay fails closed.
WT_COMPOSE_BASE ?= compose.yaml
WT_COMPOSE_OVERLAY ?= compose.override.yaml
ifeq ($(shell [ "$$(git rev-parse --absolute-git-dir 2>/dev/null)" != "$$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" ] && echo linked),linked)
override export COMPOSE_FILE := $(WT_COMPOSE_BASE):$(WT_COMPOSE_OVERLAY)
override export COMPOSE_PROJECT_NAME :=
endif
