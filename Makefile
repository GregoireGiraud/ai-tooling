.PHONY: local-marketplace gitlab-marketplace codex-marketplace validate

MARKETPLACE_NAME := custom-copilot
GITLAB_MARKETPLACE_URL := https://gitlab.com/GregoireGiraud/custom-copilot.git

local-marketplace:
	- copilot plugin marketplace remove $(MARKETPLACE_NAME)
	copilot plugin marketplace add $(CURDIR)

gitlab-marketplace:
	- copilot plugin marketplace remove $(MARKETPLACE_NAME)
	copilot plugin marketplace add $(GITLAB_MARKETPLACE_URL)

codex-marketplace:
	codex plugin marketplace add $(CURDIR)

validate:
	python3 scripts/validate-marketplaces.py
