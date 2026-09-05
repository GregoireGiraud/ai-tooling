# AI Tooling

`ai-tooling` is a personal marketplace for AI development tooling: reusable plugins, skills,
hooks, MCP integrations, and agents for GitHub Copilot and Codex.

The repository keeps one portable workflow source in `SKILL.md` files and supplies thin client
manifests and marketplaces around it. Editor-specific configuration is optional and is not the
source of truth.

## Repository layout

```text
ai-tooling/
├── AGENTS.md                          # canonical repository policy
├── .github/plugin/marketplace.json    # GitHub Copilot marketplace
├── .agents/plugins/marketplace.json   # Codex marketplace
└── plugins/
    ├── customizations/
    ├── documentation/
    ├── git-workflow/
    ├── review/
    └── symfony/
```

Each plugin directory contains the Copilot `plugin.json` and the Codex
`.codex-plugin/plugin.json`. Reusable behavior belongs in its `skills/` directories. Copilot-only
custom agents remain adapters around those skills.

## Current plugins

| Plugin           | Version | Description                                             |
| ---------------- | ------: | ------------------------------------------------------- |
| `customizations` |   0.1.2 | Package and promote reusable agent customizations       |
| `documentation`  |   0.1.1 | Documentation-first skill with a Copilot agent adapter  |
| `git-workflow`   |   0.6.0 | Guarded Git and GitLab workflows                        |
| `review`         |   0.1.1 | Strict maintainability and structural code review       |
| `symfony`        |   0.1.1 | Isolated Symfony external HTTP API integration patterns |

## GitHub Copilot CLI

Register the local or remote Copilot marketplace, then install the plugins you need:

```bash
make copilot-local-marketplace
copilot plugin install customizations@ai-tooling
copilot plugin install documentation@ai-tooling
copilot plugin install git-workflow@ai-tooling
copilot plugin install review@ai-tooling
copilot plugin install symfony@ai-tooling
```

For the remote GitLab marketplace:

```bash
make copilot-gitlab-marketplace
```

## Codex

Codex uses the repo marketplace at `.agents/plugins/marketplace.json`. Register it once and then
install the matching plugin package:

```bash
make codex-local-marketplace
codex plugin add customizations@ai-tooling
codex plugin add documentation@ai-tooling
codex plugin add git-workflow@ai-tooling
codex plugin add review@ai-tooling
codex plugin add symfony@ai-tooling
```

Use a new Codex thread after reinstalling a changed plugin so the updated skills are loaded.

The root `.codex-plugin/plugin.json` and linked `skills/` directory remain an aggregate local
bundle for development. Marketplace installation uses the individual plugin packages so Codex and
Copilot expose the same capabilities and versions.

The Copilot marketplace revision in `.github/plugin/marketplace.json` and the version of the
aggregate Codex bundle in `.codex-plugin/plugin.json` must remain aligned. Both currently use
revision `0.4.3`.

## Versioning and quality gates

When changing a published plugin, increment its patch version in both manifests and its README.
When changing marketplace packaging, increment the shared marketplace revision in both the Copilot
marketplace metadata and the aggregate Codex bundle. Keep both marketplace catalogs synchronized.

Apply all safe automatic Markdown fixes before committing:

```bash
make format
```

Run the complete non-mutating quality gate:

```bash
make lint
```

Install the repository-managed pre-commit hook once per clone so every commit runs `make lint`:

```bash
make install-hooks
```

Local Node tooling runs in Docker with locked dependencies. GitLab CI runs the same `make lint`
target for merge requests and branch pipelines.

## Notes

- Repository instruction files are source material for promotion, not plugin-native runtime components.
- `AGENTS.md` is canonical; `.github/copilot-instructions.md` is only a Copilot compatibility adapter.
- Plugin names should remain short and capability-driven.
