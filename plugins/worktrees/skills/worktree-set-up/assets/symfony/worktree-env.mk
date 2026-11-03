# Copy the files of this folder to .make/ and compose.worktree.tpl.yaml next to compose.yaml.
# Include this file after worktree.mk; adapt services, copied files and test database preparation.
# Relative paths: Make splits include and function arguments on spaces.
WT_ENV_DIR := $(dir $(lastword $(MAKEFILE_LIST)))
WT_COMPOSE_SCRIPT := $(abspath $(WT_ENV_DIR)worktree-compose.sh)
include $(WT_ENV_DIR)worktree-compose.mk
# Folder holding compose.yaml, relative to the repository root.
WT_COMPOSE_DIR ?= .
WT_SERVICES ?= app db
# Empty WT_DB_SERVICE or WT_TEST_DB_TARGET skips the database wait or preparation.
WT_DB_SERVICE ?= db
WT_TEST_DB_TARGET ?= migrate-test
# Copied from the main clone when missing, relative to WT_COMPOSE_DIR.
WT_COPY ?= vendor .env.local .env.test.local
# Image build contexts, relative to WT_COMPOSE_DIR; their tracked content must match the main clone.
WT_IMAGE_CONTEXTS ?= docker
export WT_COMPOSE_SCRIPT WT_COMPOSE_BASE WT_COMPOSE_OVERLAY WT_COMPOSE_DIR WT_SERVICES WT_DB_SERVICE WT_TEST_DB_TARGET WT_COPY WT_IMAGE_CONTEXTS

worktree-env-bootstrap worktree-env-up worktree-env-down worktree-env-rm:
	@bash "$$WT_COMPOSE_SCRIPT" "$(@:worktree-env-%=%)"
