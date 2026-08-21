.PHONY: copilot-local-marketplace copilot-gitlab-marketplace codex-local-marketplace codex-gitlab-marketplace validate

MARKETPLACE_NAME := ai-tooling
GITLAB_MARKETPLACE_URL := https://gitlab.com/GregoireGiraud/ai-tooling.git

copilot-local-marketplace:
	- copilot plugin marketplace remove $(MARKETPLACE_NAME)
	copilot plugin marketplace add $(CURDIR)

copilot-gitlab-marketplace:
	- copilot plugin marketplace remove $(MARKETPLACE_NAME)
	copilot plugin marketplace add $(GITLAB_MARKETPLACE_URL)

codex-local-marketplace:
	- codex plugin marketplace remove $(MARKETPLACE_NAME)
	codex plugin marketplace add $(CURDIR)

codex-gitlab-marketplace:
	- codex plugin marketplace remove $(MARKETPLACE_NAME)
	codex plugin marketplace add $(GITLAB_MARKETPLACE_URL)

validate:
	python3 scripts/validate-marketplaces.py
