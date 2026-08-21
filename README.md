# Custom Copilot

`custom-copilot` is a personal marketplace for reusable GitHub Copilot and Codex plugins.

The repository keeps one portable workflow source in `SKILL.md` files and supplies thin client
manifests and marketplaces around it. Editor-specific configuration is optional and is not the
source of truth.

## Repository layout

```text
custom-copilot/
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

| Plugin | Version | Description |
| --- | ---: | --- |
| `customizations` | 0.1.2 | Package and promote reusable agent customizations |
| `documentation` | 0.1.1 | Documentation-first skill with a Copilot agent adapter |
| `git-workflow` | 0.4.3 | Guarded Git and GitLab workflows |
| `review` | 0.1.1 | Strict maintainability and structural code review |
| `symfony` | 0.1.1 | Isolated Symfony external HTTP API integration patterns |

## GitHub Copilot CLI

Register the local or remote Copilot marketplace, then install the plugins you need:

```bash
make local-marketplace
copilot plugin install customizations@custom-copilot
copilot plugin install documentation@custom-copilot
copilot plugin install git-workflow@custom-copilot
copilot plugin install review@custom-copilot
copilot plugin install symfony@custom-copilot
```

For the remote GitLab marketplace:

```bash
make gitlab-marketplace
```

## Codex

Codex uses the repo marketplace at `.agents/plugins/marketplace.json`. Register it once and then
install the matching plugin package:

```bash
make codex-marketplace
codex plugin add customizations@custom-copilot
codex plugin add documentation@custom-copilot
codex plugin add git-workflow@custom-copilot
codex plugin add review@custom-copilot
codex plugin add symfony@custom-copilot
```

Use a new Codex thread after reinstalling a changed plugin so the updated skills are loaded.

The root `.codex-plugin/plugin.json` and linked `skills/` directory remain an aggregate local
bundle for development. Marketplace installation uses the individual plugin packages so Codex and
Copilot expose the same capabilities and versions.

## Versioning and validation

When changing a published plugin, increment its patch version in both manifests and its README.
Keep both marketplace catalogs synchronized and run:

```bash
make validate
```

## Notes

- Repository instruction files are source material for promotion, not plugin-native runtime components.
- `AGENTS.md` is canonical; `.github/copilot-instructions.md` is only a Copilot compatibility adapter.
- Plugin names should remain short and capability-driven.
