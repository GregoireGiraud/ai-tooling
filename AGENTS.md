# Custom Copilot - Agent Instructions

This repository is the personal marketplace for reusable GitHub Copilot plugins.

## Repository Role

- `plugins/<name>/` contains installable personal plugin payloads
- `.github/plugin/marketplace.json` is the source of truth for marketplace registration
- this repository is allowed to host personal workflows that are opinionated, rough, or specific, but correspond to my usage on any project

## Packaging Rules

- use only plugin-supported components in published plugins: agents, skills, commands, hooks, MCP servers, or LSP servers
- repository instruction files may be source material for promotion, but do not copy them into plugins as if they were plugin-native runtime components
- if instruction content is promoted, rewrite it into a portable skill, agent, hook policy, command, or another supported component

## Editing Guidance

- keep marketplace metadata and plugin manifests synchronized
- prefer small capability-driven plugins over a single dump plugin
- keep personal preferences explicit when they are part of the plugin contract
- remove accidental repo-specific assumptions unless the plugin is intentionally bound to that environment

## Documentation

You should document each sub readme of each plugin with the following sections:

**Header:**
```
# [Plugin Name]
**Version: X.Y.Z** | [custom-copilot marketplace](../..)
One-line description.
```

**Components Table:**
```
| Name | Type | Description |
| [name](path/file.md) | Skill/Agent/Hook | What it does in one sentence |
```

## Portable skills

Repository-specific skills belong in .agents/skills.
