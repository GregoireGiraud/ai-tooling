# Custom Copilot

`custom-copilot` is the personal marketplace for GitHub Copilot plugins that are useful across repositories but are not meant to live in a shared team marketplace.

Use this repository to keep personal workflows, experiments, and reusable customizations in one place instead of moving zip files or ad hoc copies around.

## VS Code Vs Copilot CLI

The plugin payload format is shared, but discovery and installation differ by client.

- Copilot CLI uses `copilot plugin ...` commands and installs plugins into the CLI plugin area.
- VS Code uses the Agent Plugins feature and discovers marketplaces from `chat.plugins.marketplaces` or direct plugin paths from `chat.pluginLocations`.
- Installing a plugin with Copilot CLI does not automatically make it appear in VS Code.
- Registering a marketplace in VS Code settings does not automatically register it for Copilot CLI.

Use the same marketplace and plugin names in both places, but treat CLI registration and VS Code registration as separate setup steps.

## Positioning

- shared team marketplace: curated, team-shared, normalized plugins
- `custom-copilot`: personal, reusable, faster-moving plugins and workflows
- move a plugin from `custom-copilot` to a shared team marketplace only once it is portable enough for team-wide usage

## Marketplace Layout

```text
custom-copilot/
├── .github/plugin/marketplace.json
└── plugins/
    ├── customizations/
    ├── documentation/
    └── git/
```

## Current Plugins

- `customizations`: personal workflows for packaging, promoting, and maintaining GitHub Copilot customizations
- `documentation`: documentation-first agent for creating and maintaining project docs aligned with the codebase
- `git`: personal Git and GitLab workflows for commits, branch submission, and `glab` usage

## Usage

## VS Code Setup

VS Code agent plugins are currently a separate feature surface from Copilot CLI.

To make this marketplace browsable from VS Code, enable plugins and register the marketplace in your VS Code settings located at `~/.config/Code/User/settings.json`.

For local testing of plugins, use:

```json
{
    "chat.plugins.enabled": true,
    "chat.plugins.marketplaces": [
        "file:///home/ggiraud/Documents/www/custom-copilot",
        "github/copilot-plugins",
        "github/awesome-copilot"
    ]
}
```

For remote usage, use the GitLab repository instead:

```json
{
    "chat.plugins.enabled": true,
    "chat.plugins.marketplaces": [
        "https://gitlab.com/GregoireGiraud/custom-copilot.git",
        "github/copilot-plugins",
        "github/awesome-copilot"
    ]
}
```

After changing those settings, reload the VS Code window and browse plugins from the Agent Plugins view or Chat Customizations UI.

## Copilot CLI

Run:

```bash
make gitlab-marketplace
copilot plugin install customizations@custom-copilot
copilot plugin install documentation@custom-copilot
copilot plugin install git@custom-copilot
```

For local development, use:

```bash
make local-marketplace
copilot plugin install customizations@custom-copilot
copilot plugin install documentation@custom-copilot
copilot plugin install git@custom-copilot
```

## Local Vs Remote

Marketplace identity comes from the top-level `name` field in `.github/plugin/marketplace.json`.

That means both the local clone and the GitLab repository register as the same marketplace name: `custom-copilot`.

In practice, you should treat them as two sources for the same marketplace, not as two distinct marketplaces.

If you want to switch from one source to the other, remove and re-add it:

```bash
copilot plugin marketplace remove custom-copilot
copilot plugin marketplace add /home/ggiraud/Documents/www/custom-copilot
```

or simply:

```bash
make local-marketplace
```

or:

```bash
copilot plugin marketplace remove custom-copilot
copilot plugin marketplace add https://gitlab.com/GregoireGiraud/custom-copilot.git
```

or simply:

```bash
make gitlab-marketplace
```

Use the local source while developing the marketplace itself. Use the GitLab source for normal personal usage across machines.

If you ever want both registered at the same time, the local working copy would need a different marketplace name such as `custom-copilot-local`, but that should be treated as a temporary development variant rather than the canonical marketplace.

## Notes

- repository instruction files are valid source material for promotion but are not shipped as first-class plugin components
- plugin names should stay short and capability-driven so marketplace install names remain obvious