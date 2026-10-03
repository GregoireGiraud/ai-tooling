.DEFAULT_GOAL := help
.PHONY: claude-local-marketplace claude-gitlab-marketplace copilot-local-marketplace copilot-gitlab-marketplace codex-local-marketplace codex-gitlab-marketplace format format-check help install-hooks lint markdown-lint test validate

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

validate: ## Validate plugins, skills, components, and catalog invariants
	python3 scripts/validate-marketplaces.py

test: ## Verify validator and hook regression fixtures
	python3 -m unittest discover -s tests

lint: format-check markdown-lint validate test ## Run all deterministic quality gates

install-hooks: ## Install repository Git hooks
	git config core.hooksPath .githooks
