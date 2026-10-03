.DEFAULT_GOAL := help
.PHONY: claude-local-marketplace claude-gitlab-marketplace copilot-local-marketplace copilot-gitlab-marketplace codex-local-marketplace codex-gitlab-marketplace format format-check help install-hooks lint markdown-lint test test-hooks test-validator validate validate-agents validate-catalogs validate-hooks validate-packaging validate-references validate-schemas validate-skills

MARKETPLACE_NAME := ai-tooling
GITLAB_MARKETPLACE_URL := https://gitlab.com/GregoireGiraud/ai-tooling.git
NODE_IMAGE := node:24.8.0-alpine3.22

ifeq ($(CI),true)
NPM := npm
else
NPM := docker run --rm --network host --user $(shell id -u):$(shell id -g) -e HOME=/tmp -v $(CURDIR):/workspace -w /workspace $(NODE_IMAGE) npm
endif

help: ## Outputs this help screen
	@grep -E '(^[0-9a-zA-Z_%-]+:.*?##.*$$)|(^##)' $(firstword $(MAKEFILE_LIST)) | awk 'BEGIN {FS = ":.*?## "}{printf "\033[32m%-30s\033[0m %s\n", $$1, $$2}' | sed -e 's/\[32m##/[33m/'

copilot-local-marketplace: ## Install this local marketplace in Copilot
	- copilot plugin marketplace remove $(MARKETPLACE_NAME)
	copilot plugin marketplace add $(CURDIR)

copilot-gitlab-marketplace: ## Install the GitLab marketplace in Copilot
	- copilot plugin marketplace remove $(MARKETPLACE_NAME)
	copilot plugin marketplace add $(GITLAB_MARKETPLACE_URL)

codex-local-marketplace: ## Install this local marketplace in Codex
	- codex plugin marketplace remove $(MARKETPLACE_NAME)
	codex plugin marketplace add $(CURDIR)

codex-gitlab-marketplace: ## Install the GitLab marketplace in Codex
	- codex plugin marketplace remove $(MARKETPLACE_NAME)
	codex plugin marketplace add $(GITLAB_MARKETPLACE_URL)

claude-local-marketplace: ## Install this local marketplace in Claude Code
	- claude plugin marketplace remove $(MARKETPLACE_NAME)
	claude plugin marketplace add $(CURDIR)

claude-gitlab-marketplace: ## Install the GitLab marketplace in Claude Code
	- claude plugin marketplace remove $(MARKETPLACE_NAME)
	claude plugin marketplace add $(GITLAB_MARKETPLACE_URL)

node_modules/.package-lock.json: package-lock.json
	$(NPM) ci

format: node_modules/.package-lock.json ## Fix deterministic formatting issues
	$(NPM) run format

format-check: node_modules/.package-lock.json ## Check formatting without modifying files
	$(NPM) run format:check

markdown-lint: node_modules/.package-lock.json ## Lint Markdown files
	$(NPM) run markdown:lint

validate-schemas: ## Validate official plugin and MCP schemas
	python3 scripts/validate-marketplaces.py --check schemas

validate-skills: ## Validate skill YAML and metadata
	python3 scripts/validate-marketplaces.py --check skills

validate-references: ## Validate local skill references
	python3 scripts/validate-marketplaces.py --check references

validate-packaging: ## Validate distributed paths, symlinks, and adapters
	python3 scripts/validate-marketplaces.py --check packaging

validate-catalogs: ## Validate AI Tooling catalog and version invariants
	python3 scripts/validate-marketplaces.py --check catalogs

validate-hooks: ## Validate client hook configurations
	python3 scripts/validate-marketplaces.py --check hooks

validate-agents: ## Validate Copilot agent metadata
	python3 scripts/validate-marketplaces.py --check agents

validate: validate-schemas validate-skills validate-references validate-packaging validate-catalogs validate-hooks validate-agents ## Run all static validation checks

test-validator: ## Verify validator regression fixtures
	python3 -m unittest discover -s tests -p 'test_marketplaces.py'

test-hooks: ## Verify hook behavior without GitLab access
	python3 -m unittest discover -s tests -p 'test_git_repo_status_hook.py'

test: test-validator test-hooks ## Run all deterministic tests

lint: format-check markdown-lint validate test ## Run all deterministic quality gates

install-hooks: ## Install repository Git hooks
	git config core.hooksPath .githooks
