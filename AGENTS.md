# AI Tooling — Agent Instructions

This repository is a public marketplace of reusable development tooling for Codex,
GitHub Copilot, and Claude Code.

## Repository role

- `plugins/<name>/` contains installable plugin packages.
- `.github/plugin/marketplace.json` is the Copilot catalog.
- `.claude-plugin/marketplace.json` adapts the catalog to Claude Code.
- `.agents/plugins/marketplace.json` adapts the catalog to the Codex format.
- Workflows may be personal and opinionated when useful across projects; document those preferences.

## Packaging

- Publish a root `plugin.json` conforming to Agent Plugins 1.0; it owns portable identity and metadata.
- Keep workflows in `plugins/<name>/skills/**/SKILL.md` and let clients discover them from `skills/`.
- Put portable MCP servers in `mcp.json` with the corresponding Agent Plugins schema.
- Put OpenAI settings in `extensions.com.openai` and Copilot files under `com.github.copilot/`.
- Expose the same manifest to Claude Code through a `.claude-plugin/plugin.json` link to `../plugin.json`.
- Keep only necessary client adapters; resolved paths must remain inside the package.
- Repository instruction files may inform a promotion. Rewrite their behavior into a skill,
  agent, hook, or command supported by the target client before publishing it.

## Editing guidance

- Keep catalogs aligned by plugin name and order. Local source paths and pinned upstream sources must match their client formats.
- When adding, renaming, or removing a plugin, update its install lines for every client in the README `Installation` section.
- Catalogs identify locations; portable metadata belongs in plugin manifests.
- Use the repository-local [versioning skill](.agents/skills/versioning/SKILL.md) to choose plugin and marketplace versions before publishing a change or amending its release classification. Choose that version once per change and keep it throughout review iterations before publication.
- Align the plugin README version, then run `make format` and `make lint` before publishing.
- Keep the catalog revision equal in the Copilot and Claude Code catalogs. Keep upstream pins in `scripts/upstream-plugins.json` and all three client catalogs.
- Prefer plugins with one coherent capability and make personal preferences explicit in their contract.
- Remove accidental project-specific assumptions unless the plugin explicitly targets that environment.

## Canonical instructions

`AGENTS.md` defines repository policy. `.github/copilot-instructions.md` and `CLAUDE.md`
are thin adapters that point here. Portable skills and repository conventions are the sources of
truth; editor settings remain optional.

## Language and documentation

Keep this entire repository in English, including documentation, agent instructions, skill
references, examples, diagrams, plugin descriptions, and default prompts. This repository-specific
rule overrides broader documentation-language preferences. Keep code, comments, and tests in English.
Published workflows must respect an explicit user language or the target project's conventions.
When neither specifies a language, use the workflow's documented default; ticket creation defaults
to French.

Each plugin README includes a header and a component table:

```markdown
# [Plugin Name]

**Version: X.Y.Z** | [ai-tooling marketplace](../..)

One-line description.

| Name                 | Type             | Description                 |
| -------------------- | ---------------- | --------------------------- |
| [name](path/file.md) | Skill/Agent/Hook | One-line capability summary |
```

Repository-specific skills belong in `.agents/skills`.

## Git push policy

Execute routine inspection, branching, staging, commits, and pushes autonomously within the user-authorized task scope.
This repository-specific rule must remain outside published skills.
