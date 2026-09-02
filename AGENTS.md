# AI Tooling - Agent Instructions

This repository is the personal marketplace for reusable AI development tooling for GitHub Copilot and Codex.

## Repository Role

- `plugins/<name>/` contains installable personal plugin payloads
- `.github/plugin/marketplace.json` is the GitHub Copilot marketplace catalog
- `.agents/plugins/marketplace.json` is the Codex marketplace catalog
- this repository is allowed to host personal workflows that are opinionated, rough, or specific, but correspond to my usage on any project

## Packaging Rules

- use only plugin-supported components in published plugins: agents, skills, commands, hooks, MCP servers, or LSP servers
- keep reusable behavior in `plugins/<name>/skills/**/SKILL.md`; client manifests are adapters
- every published plugin must have both `plugin.json` and `.codex-plugin/plugin.json` manifests
- repository instruction files may be source material for promotion, but do not copy them into plugins as if they were plugin-native runtime components
- if instruction content is promoted, rewrite it into a portable skill, agent, hook policy, command, or another supported component

## Editing Guidance

- keep marketplace metadata and plugin manifests synchronized
- keep the two marketplace catalogs synchronized by plugin name, order, and source path
- keep the Copilot marketplace revision and aggregate Codex bundle revision equal
- keep the Copilot and Codex plugin names and base semantic versions equal
- increment the affected plugin patch version for every published behavior or packaging change
- update the matching README version, run `make format`, and run `make lint` before publishing
- treat `.github/plugin/marketplace.json` metadata version and `.codex-plugin/plugin.json` version as one shared marketplace revision
- prefer small capability-driven plugins over a single dump plugin
- keep personal preferences explicit when they are part of the plugin contract
- remove accidental repo-specific assumptions unless the plugin is intentionally bound to that environment

## Canonical instructions

`AGENTS.md` is the canonical repository policy. `.github/copilot-instructions.md` is only a thin
Copilot compatibility adapter and must not become a second source of truth. Prefer portable Agent
Skills and repository standards over editor-specific configuration such as `.vscode/` or `.idea/`.

## Documentation

You should document each sub readme of each plugin with the following sections:

**Header:**

```
# [Plugin Name]
**Version: X.Y.Z** | [ai-tooling marketplace](../..)
One-line description.
```

**Components Table:**

```
| Name | Type | Description |
| [name](path/file.md) | Skill/Agent/Hook | What it does in one sentence |
```

## Portable skills

Repository-specific skills belong in .agents/skills.

## Git push policy

For this repository, execute routine Git operations such as inspection, branching, staging, and
committing without asking for command validation. Ask the user for approval immediately before
each `git push`. This repository-specific policy must not be embedded in reusable plugin skills.
