# Copy these files to .make/ and the Compose template to the repository root.
# Include this file after worktree.mk; adapt service names and test DB preparation.
WT_COMPOSE_SCRIPT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))worktree-compose.sh)
WT_COMPOSE_BASE ?= compose.yaml
WT_COMPOSE_OVERLAY ?= compose.worktree.yaml
WT_SERVICES ?= app db
WT_DB_SERVICE ?= db
WT_COPY ?= vendor node_modules .env.local .env.test.local
WT_TEST_DB_TARGET ?= migrate-test
export WT_COMPOSE_SCRIPT WT_COMPOSE_BASE WT_COMPOSE_OVERLAY WT_SERVICES WT_DB_SERVICE WT_COPY WT_TEST_DB_TARGET

# Every ordinary Make recipe using docker compose inherits this selection.
# A missing generated overlay fails closed, including before bootstrap.
ifeq ($(shell test -f .git && echo linked),linked)
override export COMPOSE_FILE := $(WT_COMPOSE_BASE):$(WT_COMPOSE_OVERLAY)
override export COMPOSE_PROJECT_NAME :=
endif

worktree-env-bootstrap worktree-env-up worktree-env-down worktree-env-rm:
	@bash "$$WT_COMPOSE_SCRIPT" "$(@:worktree-env-%=%)"
