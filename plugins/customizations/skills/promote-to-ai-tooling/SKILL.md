---
name: promote-to-ai-tooling
description: "Promote tested AI development customizations from the current repository into the public ai-tooling plugin marketplace for Codex, GitHub Copilot, and Claude Code."
argument-hint: "Plugin intent, source repo context, or files to promote"
---

# Promote To AI Tooling

Use this skill when AI development assets have already been tested somewhere and should now become a reusable plugin inside the `ai-tooling` marketplace repository. Promotions must keep the supported client catalogs aligned.

This is a promotion workflow, not an ideation workflow. The source material already exists somewhere else and must be inspected, selected, normalized, and packaged.

## Client Parity Rule

Use one canonical `plugin.json` conforming to Agent Plugins 1.0 for portable identity and metadata.
Expose it to Claude Code through `.claude-plugin/plugin.json`, and keep only necessary client
adapters. Codex and Copilot use the marketplace catalogs in `.agents/plugins/marketplace.json`
and `.github/plugin/marketplace.json`; Claude Code reuses the Copilot catalog. Keep plugin names,
versions, and source locations aligned. Add client-specific configuration only when that client
requires it, such as Codex settings under `extensions.com.openai` or Copilot files under
`com.github.copilot/`.

Important platform constraint: repository instruction files such as `copilot-instructions.md` and `*.instructions.md` are supported in repository contexts, but they are not plugin-native runtime components. When they are selected for promotion, the workflow must warn about this distinction and rewrite them into supported plugin components such as skills, agents, hooks, MCP server definitions, or commands where appropriate.

## Core Outcome

By the end of this workflow, the agent should have:

- identified the exact source customization files to promote
- clarified the plugin purpose, scope, and target identity with the user
- created or updated a normalized plugin under `ai-tooling/plugins/<plugin-id>` using only plugin-supported components
- generated or updated the canonical Agent Plugins 1.0 `plugin.json` and required client adapters
- updated the Copilot and Codex marketplace registrations in `ai-tooling/.github/plugin/marketplace.json` and `ai-tooling/.agents/plugins/marketplace.json`
- kept plugin names, versions, source paths, and marketplace order synchronized across clients
- surfaced any files that were intentionally excluded or need manual follow-up

## Default Assumptions

Unless the user says otherwise:

- write directly into the user's local `ai-tooling` clone
- inspect customization sources in the current repository first
- inspect `.copilot/**`, `.agents/**`, `.github/**`, and any relevant `AGENTS.md` files
- if the user references a user-level customization path such as `~/.copilot/**/*`, ask for explicit paths before reading anything outside the workspace
- normalize promoted assets into marketplace conventions rather than copying repo layout blindly
- register the plugin in the marketplace manifest automatically once the promoted plugin structure is coherent
- keep personal conventions when they are intentional, but strip accidental repo coupling

## Clarification-First Rule

Do not guess what should be promoted.

Before editing files in ai-tooling, ask the user to confirm the promotion contract when it is ambiguous. Keep the questions short and explicit, using the host's native question flow when available.

If any selected source file is an instruction file such as copilot-instructions.md, \*.instructions.md, or an AGENTS.md file that behaves as repo-level guidance, pause and warn that these files work as repository-scoped instructions but do not ship as first-class plugin components. Then ask the user to determine whether the goal is:

- to keep the behavior as repo-scoped instructions only
- to rewrite it into a portable plugin-native component for personal reuse
- to keep it personal for now and later promote the cleaned-up result to a shared team marketplace

At minimum, confirm:

1. the plugin id and human-readable name
2. whether this is a new plugin or an update to an existing one
3. the local path of the `ai-tooling` clone if it is not already obvious
4. the exact source files or directories to inspect
5. which files are in scope for promotion and which are intentionally excluded
6. whether repo-specific details should be removed or preserved during normalization
7. how instruction files should be transformed into plugin-native components
8. whether the resulting plugin is meant to stay personal or is a likely candidate for later promotion to a shared team marketplace
9. which client-specific hooks, MCP definitions, or adapters are needed alongside the canonical plugin

If the source set is broad or unclear, ask follow-up questions until the file set is explicit.

## Suggested Clarification Prompts

Use targeted questions like these when needed:

- What should this plugin be called in the marketplace?
- Is this a new plugin or an update to an existing plugin?
- Where is your local `ai-tooling` clone?
- Which exact files or folders should be promoted?
- Should I inspect `.copilot`, `.github`, `AGENTS.md`, or additional explicit paths?
- Which files are reference material only and should not be copied into the plugin?
- What repo-specific wording, paths, or assumptions should be generalized?
- Should the plugin expose agents, skills, hooks, MCP or LSP config, or only a subset?
- If instruction files are selected, should they become a skill, an agent, a hook policy, or reference material for a rewrite?
- Is this plugin expected to remain personal, or should it stay portable enough for later promotion to a shared team marketplace?

## Source Discovery Workflow

### 1. Identify Candidate Inputs

Inspect the current repository for candidate assets such as:

- `.copilot/instructions/**`
- `.copilot/agents/**`
- `.copilot/skills/**`
- `.agents/skills/**`
- `.copilot/hooks/**`
- `.github/copilot-instructions.md`
- nested AGENTS.md files
- `.github/agents/**`
- `.github/skills/**` (legacy location)
- `.github/hooks/**`
- nearby or repo-level `AGENTS.md`

If the user also wants files from outside the workspace, do not scan broadly. Ask for explicit absolute paths and read only what is relevant.

### 2. Build the Promotion Set

Present the candidate files back to the user in a compact grouped form and confirm the exact promotion set before transforming anything.

The promotion set should distinguish:

- files to copy with minimal edits
- files to rewrite into canonical plugin structure
- files to exclude from the plugin
- files that are useful context but should only inform the rewrite

### 3. Assess Portability

For each selected file group, determine whether it is:

- already portable as-is
- intentionally personal and acceptable as a personal plugin contract
- tied to the source repository structure and in need of rewriting
- too repo-specific and better omitted

Instruction files almost always belong in the third or fourth category. Treat them as source guidance to transform, not as final plugin files to copy verbatim.

Before rewriting instruction files, explicitly explain what is happening:

- the file works as an instruction in a repository context
- the marketplace cannot distribute it as an instruction file component
- promotion therefore means converting its intent into a portable plugin-native shape

Examples of coupling to detect:

- references to workspace-only paths
- instructions that assume unrelated project structure
- file globs that only make sense in the source repository
- team or organization rules that do not belong in a personal reusable plugin

If the selected instruction content is mostly global team policy rather than a reusable personal workflow, recommend keeping it outside `ai-tooling` or promoting the cleaned result into a shared team marketplace later.

## Target Plugin Structure

Normalize the promoted output into a standard plugin layout such as:

```text
plugins/<plugin-id>/
├── plugin.json
├── README.md
├── agents/
├── skills/
├── mcp.json
├── hooks/
├── com.github.copilot/
└── com.openai/
```

Only create the directories that are actually needed. The Claude Code adapter lives at `.claude-plugin/plugin.json` and points to `../plugin.json`.

If the promoted material is mostly instructions and cannot map cleanly to plugin-native components, stop and explain what does not fit yet rather than forcing a poor structure.

## Normalization Rules

- prefer a clear capability-driven plugin name such as `git`, `review`, `docs`, or `customizations`
- when targeting `ai-tooling`, optimize naming so installs read naturally as `<plugin>@ai-tooling`
- remove accidental source-repo-specific references unless they are intentionally part of the plugin contract
- keep the smallest set of promoted files that still preserves the useful behavior
- rewrite instruction content so it becomes a reusable plugin-native workflow, not the accidental history of the source repo
- preserve the substance of tested guidance while removing local noise
- keep descriptions specific enough that the agent can discover the plugin later
- when promoting a skill, ensure the `description` contains clear trigger phrases
- do not copy `.instructions.md` or `copilot-instructions.md` into the plugin as if they were supported runtime components
- if a promoted plugin later becomes broadly useful, treat a shared team marketplace as the next curation target

## Writing Workflow

### 1. Locate Target Repo

Confirm the local path to the `ai-tooling` clone if it is not already known.

If the path is missing or inaccessible, stop and ask for the correct location.

### 2. Check Existing Plugin State

Before writing:

- inspect whether `plugins/<plugin-id>` already exists
- inspect whether the plugin is already listed in `.github/plugin/marketplace.json`
- determine whether this is a create or update operation

### 3. Create or Update Plugin Files

At minimum, create or update:

- `plugins/<plugin-id>/plugin.json`
- `plugins/<plugin-id>/README.md`
- the promoted component files under `agents/`, `skills/`, `commands/`, or other plugin-supported directories that actually apply

The plugin manifest should reflect the actual directories that exist.

### 4. Register Marketplace Entries

Update both `ai-tooling/.github/plugin/marketplace.json` and
`ai-tooling/.agents/plugins/marketplace.json` so the plugin is listed with:

- name
- description
- version
- source path

Keep the entries in the same order. If a plugin exists in one catalog but not the other, add or
update the missing entry before considering the promotion complete.

If an entry already exists, update it instead of duplicating it.

## Safety Rules

- never assume all candidate files should be promoted
- never silently include private or highly repo-specific material the user did not ask to package
- never overwrite an existing plugin without checking whether the operation is an update
- never register duplicate plugin names in the marketplace manifest
- never omit a required client adapter or marketplace registration
- never let plugin versions, names, or source paths diverge between catalogs
- never depend on symlinks or source-repo layout in the published plugin
- never scan the home directory broadly; require explicit paths
- never convert instruction files into plugin content without first explaining the conversion choice

## Completion Checklist

- [ ] plugin purpose and identity clarified with the user
- [ ] exact source files confirmed
- [ ] excluded files called out explicitly
- [ ] target `ai-tooling` path confirmed
- [ ] plugin created or updated under `plugins/<plugin-id>`
- [ ] the canonical manifest and required client adapters match the promoted structure
- [ ] marketplace catalogs are synchronized without duplicate entries
- [ ] instruction-file promotions were explicitly explained before conversion
- [ ] remaining portability risks or manual follow-ups reported

## Example Prompts

- `/promote-to-ai-tooling turn the current repo's Git instructions into a Codex, Copilot, and Claude Code plugin`
- `/promote-to-ai-tooling inspect .copilot, .agents, and .github here, then propose what should become plugins/git`
- `/promote-to-ai-tooling promote these exact files into ai-tooling as a new plugin`
- `/promote-to-ai-tooling update the existing customizations plugin across supported clients`
