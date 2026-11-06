# AI Tooling

A public marketplace of reusable plugins for Codex, GitHub Copilot, and Claude Code.
Reusable workflows live in skills and are written once.

## Structure

```text
ai-tooling/
├── AGENTS.md                         # Repository policy
├── .github/plugin/marketplace.json   # Copilot catalog
├── .claude-plugin/marketplace.json   # Claude Code catalog
├── .agents/plugins/marketplace.json  # Codex catalog
└── plugins/<name>/
    ├── plugin.json                  # Canonical Agent Plugins 1.0 manifest
    ├── skills/<skill>/SKILL.md       # Portable skills
    ├── .claude-plugin/plugin.json   # Internal link to ../plugin.json
    ├── com.github.copilot/          # Copilot agents and hooks, when needed
    └── com.openai/                  # Codex hook declarations, when needed
```

Each `plugin.json` declares the [Agent Plugins 1.0 schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json).
Compatible clients automatically discover `skills/` and, when present, `mcp.json`.
Codex display settings and hook declarations live in `extensions.com.openai`.
Copilot agents and hooks live under `com.github.copilot/`.

Claude Code uses the same identity through an internal `.claude-plugin/plugin.json` link.
It discovers the same skills and its native hook in `hooks/hooks.json`.
It ignores portable manifest extensions; its validator may warn about that field and the links.
`make validate` checks the canonical manifest and resolved link targets.

Catalogs list plugin names and locations. Local package versions remain in their manifests; [upstream plugin pins](docs/upstream-plugins.md) are defined in a small registry and adapted to each client catalog.
The Codex catalog retains its own format for installation policies.
The root aggregate bundle has been removed: install the plugins you need individually.

## Available plugins

| Plugin                                             | Description                                            |
| -------------------------------------------------- | ------------------------------------------------------ |
| [customizations](plugins/customizations/README.md) | Promote reusable development customizations            |
| [datadog](plugins/datadog/README.md)               | Decide and write custom Datadog spans in PHP           |
| [documentation](plugins/documentation/README.md)   | Decide when durable documentation is needed            |
| [feedback](plugins/feedback/README.md)             | Address review feedback and retain validated practices |
| [git-workflow](plugins/git-workflow/README.md)     | Implement changes and manage Git delivery              |
| [review](plugins/review/README.md)                 | Review maintainability and structural simplicity       |
| [symfony](plugins/symfony/README.md)               | Design Symfony integrations, commands, and errors      |
| [ticketing](plugins/ticketing/README.md)           | Clarify, create, and revise issue tickets              |
| [writing](plugins/writing/README.md)               | Edit English and French prose with unslop              |
| [worktrees](plugins/worktrees/README.md)           | Run Git worktrees through a Make contract              |

Upstream plugins are also available without copying their skills: [show-me and visual-pr](docs/upstream-plugins.md). Local package versions are listed in each plugin README.

## Installation

Register the marketplace once per client, then install the plugins you need. Every plugin of the
catalog is listed below; keep only the lines you want.

### VS Code

Avec VS Code 1.144 ou ultérieur, ouvrir un lien pour ajouter la marketplace ou
installer directement un plugin. VS Code demande confirmation avant de poursuivre.

[Ajouter la marketplace AI Tooling](vscode://chat-plugin/add-marketplace?ref=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git)

**Installer un plugin dans VS Code :**

- [customizations](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=customizations)
- [datadog](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=datadog)
- [documentation](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=documentation)
- [feedback](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=feedback)
- [git-workflow](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=git-workflow)
- [review](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=review)
- [symfony](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=symfony)
- [ticketing](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=ticketing)
- [writing](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=writing)
- [worktrees](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=worktrees)
- [show-me](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=show-me)
- [visual-pr](vscode://chat-plugin/install?source=https%3A%2F%2Fgitlab.com%2FGregoireGiraud%2Fai-tooling.git&plugin=visual-pr)

Pour ajouter la marketplace manuellement, ouvrir **Chat: Open Customizations**,
puis **Browse → Configure Marketplaces → Add Marketplace** et saisir
`https://gitlab.com/GregoireGiraud/ai-tooling.git`. Revenir à **Browse** pour
choisir les plugins à installer.

VS Code peut aussi découvrir les plugins installés avec Copilot CLI. Pour les
actualiser, utiliser **Chat: Update Plugins** ou les commandes de mise à jour
[ci-dessous](#refresh-codex-and-copilot). Voir la
[documentation VS Code](https://code.visualstudio.com/docs/agent-customization/agent-plugins).

### GitHub Copilot CLI

```bash
copilot plugin marketplace add https://gitlab.com/GregoireGiraud/ai-tooling.git
```

```bash
copilot plugin install customizations@ai-tooling
copilot plugin install datadog@ai-tooling
copilot plugin install documentation@ai-tooling
copilot plugin install feedback@ai-tooling
copilot plugin install git-workflow@ai-tooling
copilot plugin install review@ai-tooling
copilot plugin install symfony@ai-tooling
copilot plugin install ticketing@ai-tooling
copilot plugin install writing@ai-tooling
copilot plugin install worktrees@ai-tooling
copilot plugin install show-me@ai-tooling
copilot plugin install visual-pr@ai-tooling
```

VS Code 1.120 and later also discovers plugins installed with Copilot CLI.

### Codex

```bash
codex plugin marketplace add https://gitlab.com/GregoireGiraud/ai-tooling.git
```

```bash
codex plugin add customizations@ai-tooling
codex plugin add datadog@ai-tooling
codex plugin add documentation@ai-tooling
codex plugin add feedback@ai-tooling
codex plugin add git-workflow@ai-tooling
codex plugin add review@ai-tooling
codex plugin add symfony@ai-tooling
codex plugin add ticketing@ai-tooling
codex plugin add writing@ai-tooling
codex plugin add worktrees@ai-tooling
codex plugin add show-me@ai-tooling
codex plugin add visual-pr@ai-tooling
```

After an update, start a new conversation to load the updated skills.

### Claude Code

```bash
claude plugin marketplace add https://gitlab.com/GregoireGiraud/ai-tooling.git
```

```bash
claude plugin install customizations@ai-tooling
claude plugin install datadog@ai-tooling
claude plugin install documentation@ai-tooling
claude plugin install feedback@ai-tooling
claude plugin install git-workflow@ai-tooling
claude plugin install review@ai-tooling
claude plugin install symfony@ai-tooling
claude plugin install ticketing@ai-tooling
claude plugin install writing@ai-tooling
claude plugin install worktrees@ai-tooling
claude plugin install show-me@ai-tooling
claude plugin install visual-pr@ai-tooling
```

Local plugins expose their skills to Claude Code. The Git hook uses a shared script and
client-specific configuration formats.

### Git Workflow migration

Git Workflow 0.15.0 keeps implementation, private implementation notes, Git operations, `glab`,
and the shared session hook with its Codex, Copilot, and Claude adapters. Install the extracted
plugins for the capabilities you use:

| Previous invocation              | Current invocation           |
| -------------------------------- | ---------------------------- |
| `git-workflow:get-mr-comments`   | `feedback:get-mr-comments`   |
| `git-workflow:address-mr-review` | `feedback:address-mr-review` |
| `git-workflow:feedback-*`        | `feedback:feedback-*`        |
| `git-workflow:create-ticket`     | `ticketing:create-ticket`    |
| `git-workflow:merge-ready-prs`   | Removed                      |

There are no compatibility alias skills. Refresh the marketplace, install the extracted plugins,
and start a new conversation to expose their new namespaces. Existing `.git-workflow-feedback/`
data, rule IDs, and evidence links keep their locations and format.

| Operation                                                      | Required capability                                                                       |
| -------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Implement and deliver a change                                 | `git-workflow`, plus `mattpocock-skills:code-review` and subagents for independent review |
| Read MR feedback or collect GitLab history                     | `feedback` and `git-workflow:glab`                                                        |
| Address feedback with code changes                             | Also `git-workflow:amend-and-force-push`                                                  |
| Triage captured feedback, record rules, or run local preflight | `feedback` only                                                                           |
| Create or revise a ticket                                      | `ticketing` and an available tool for the chosen tracker                                  |

Checks happen before the operation that needs a capability. Missing skills produce an installation
instruction rather than partial code changes. The install commands above are per client; install
both `git-workflow` and `feedback` for remote review workflows. No automatic cross-plugin installer
is provided. `visual-pr` and `show-me` remain optional for the workflows that use their guidance.
See the [boundary decision](docs/adr/0001-plugin-boundaries-and-dependencies.md).

### Use a local clone

To test unpublished changes, register the clone instead of the GitLab URL. The marketplace keeps
the name `ai-tooling`, so remove the registered one first:

```bash
copilot plugin marketplace remove ai-tooling
copilot plugin marketplace add /path/to/ai-tooling
```

Codex and Claude Code use the same `plugin marketplace remove` and `plugin marketplace add`
subcommands.

### Refresh Codex and Copilot

Add this optional function to your shell configuration, then run `freshMarket` after marketplace changes are merged:

```bash
freshMarket() {
    echo "==> Codex: refresh marketplaces"
    codex plugin marketplace upgrade || return $?

    echo "==> Copilot: refresh marketplaces and update plugins"
    copilot plugin marketplace update && copilot plugin update --all
}
```

This refreshes every configured marketplace and updates every installed Copilot plugin. Check the installed plugin version with `codex plugin list --json` and `copilot plugin list`; start a new conversation to load updated skills.

### Verified compatibility and Codex limitation

The October 3, 2026 compatibility check covered five plugins with Codex CLI **0.158.0**,
Copilot CLI **1.0.87**, and Claude Code **2.1.288**. Codex and Copilot discovered all 17 skills;
Claude Code inventoried the same skills
and its `SessionStart` hook.

**Codex CLI 0.158.0 ignores hooks in Agent Plugins packages**, even with a legacy compatibility
manifest present. Skills and display settings work, but the hook no longer injects automatic Git
context in this client. The `extensions.com.openai.hooks` declaration and script are retained for
a compatible client; their presence does not prove automatic execution.
The [Codex loader checked on October 3, 2026](https://github.com/openai/codex/blob/main/codex-rs/core-plugins/src/loader.rs)
explicitly excludes these hooks. No support date has been established; verify hook loading again
after updating Codex.

## Language

Documentation, instructions, examples, and published metadata in this repository are in English.
Reusable workflows follow an explicit user language and the target project's conventions. Ticket
creation defaults to French when neither specifies a language; other workflows document their own
language defaults.

## Versions and checks

Use the repository-local [versioning skill](.agents/skills/versioning/SKILL.md) to classify plugin
and marketplace changes and select their versions. A change under `plugins/<name>/` must raise that
package's manifest version above `origin/main`, and the Copilot and Claude catalog revisions must rise
with it. `make validate` enforces both. Keep the README version equal to the manifest. Keep plugin
names and order aligned across all catalogs. Update remote pins through `scripts/upstream-plugins.json`
and its client adapters.

```bash
make format
make lint
make install-hooks
```

Node tooling uses Docker locally and the same locked dependencies in GitLab CI.
The Python validator requires `jsonschema` and PyYAML (`python3-jsonschema` and
`python3-yaml` on Debian/Ubuntu, `py3-jsonschema` and `py3-yaml` on Alpine). It uses
local copies of the official `plugin.json` and `mcp.json` schemas in
`scripts/schemas/`, without downloading them during checks.
The hook tests also require Bash, Git, and GNU `timeout` (`coreutils` on Alpine).

`make lint` runs the same four checks as the merge request pipeline:

| CI job     | Local command        | Responsibility                                                                   |
| ---------- | -------------------- | -------------------------------------------------------------------------------- |
| `format`   | `make format-check`  | Markdown formatting                                                              |
| `markdown` | `make markdown-lint` | Markdown lint rules                                                              |
| `validate` | `make validate`      | Schemas, metadata, local links, packaging, catalog invariants, and version bumps |
| `tests`    | `make test`          | Validator regression fixtures and simulated hook execution                       |

`python3 scripts/validate-marketplaces.py` takes no arguments and runs all validation
checks. It reports errors by category and exits with code 1 if any category fails. The version check compares
against `VALIDATE_BASE_REF` (default `origin/main`), which must resolve in the local clone.
Repository instructions remain in `AGENTS.md`; `.github/copilot-instructions.md`
and `CLAUDE.md` point to it.

## Compatibility references

- [Agent Plugins 1.0](https://agent-plugins.org/specification)
- [OpenAI packaging and com.openai extension](https://developers.openai.com/plugins/build/plugins)
- [GitHub Copilot CLI plugins](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
- [Claude Code manifests](https://code.claude.com/docs/en/plugins-reference)
