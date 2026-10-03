# Verify the Git Workflow session hook

The three distributed adapters invoke the same `hooks/bash/git-repo-status.sh`:

| Client                | Configuration                                                      | Root variable        |
| --------------------- | ------------------------------------------------------------------ | -------------------- |
| Claude Code           | `hooks/hooks.json`                                                 | `CLAUDE_PLUGIN_ROOT` |
| Copilot CLI / VS Code | `com.github.copilot/hooks/hooks.json`                              | `PLUGIN_ROOT`        |
| Codex                 | `com.openai/hooks.json`, declared in `extensions.com.openai.hooks` | `PLUGIN_ROOT`        |

The script path is double-quoted. Installation roots can contain spaces, and the
process working directory can differ from the plugin. The repository to inspect
comes from the hook's JSON `cwd`, through a pipe or a regular file. Bash, Git,
Python 3, and GNU `timeout` must be available in the hook execution environment;
`glab` is optional. This is a Bash hook, so use a Linux/WSL extension host rather
than assuming a native Windows PowerShell session can execute it.

## Deterministic checks

Run `make validate test` or the full `make lint`. Tests execute the
actual configured commands from relocated packages with spaces and an unrelated
working directory, without GitLab or a model. They reject the wrong root variable,
absolute/cache paths, missing scripts, and quoting that prevents expansion or
splits the path. The VS Code compatibility export is also executed.

The shared JSON output includes both top-level `additionalContext`, consumed by
[Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference), and
`hookSpecificOutput.additionalContext`, consumed by Claude, VS Code Local, and
Codex. Each runtime reads its own field.

These tests validate configuration and script execution. They do not prove that
a particular editor has discovered, enabled, trusted, and executed the hook.

## VS Code 1.140.0 root-expansion defect

The inspected VS Code Server 1.140.0 runtime has empty `pluginRootTokens` and
`pluginRootEnvVars` in its Agent Plugins format descriptor. Its hook log showed
`bash: /hooks/bash/git-repo-status.sh: No such file or directory`: the configured
`${PLUGIN_ROOT}` reached Bash without expansion or an injected variable.
The upstream [VS Code issue #335006](https://github.com/microsoft/vscode/issues/335006)
tracks the root-expansion defect. The documented [plugin root contract](https://code.visualstudio.com/docs/agent-customization/agent-plugins#plugin-environment-variables)
is therefore insufficient evidence of support in an installed runtime.

The hook-specific [PR #338967](https://github.com/microsoft/vscode/pull/338967)
was merged on September 30 and targets **1.141.0**. It adds `hookPluginRoot` and
expands/injects `PLUGIN_ROOT` for Agent Plugins hooks in Local sessions. The
subsequent [PR #338995](https://github.com/microsoft/vscode/pull/338995) fixes MCP
root handling separately. Updating the editor and its remote/WSL server to a
build containing #338967 should remove the need for the compatibility export;
confirm with a new session and the hook logs.

Check your actual JavaScript bundle (the path is supplied by you, never embedded
in the distributed hooks):

```bash
python3 scripts/check-vscode-hook-runtime.py /path/to/out/vs/workbench/api/node/extensionHostProcess.js
```

Desktop bundles can also be inspected with `workbench.desktop.main.js`. Exit 1
means the known empty-array defect was found without the newer hook adapter; exit 2 means the bundle could not be
recognized or read. Exit 0 only means a root-expansion descriptor or the newer `hookPluginRoot` adapter was found;
actual hook execution still needs confirmation in the editor logs.

### Compatibility export

For affected runtimes, export the same plugin skills and shared hook in the
[Claude plugin format supported by VS Code](https://code.visualstudio.com/docs/agent-customization/agent-plugins#plugin-formats):

```bash
python3 scripts/prepare-vscode-plugin.py /path/to/new/git-workflow-vscode
```

The command prints the `chat.pluginLocations` entry to add to VS Code settings.
The destination must be new; existing files are never overwritten. The export
contains a regular `.claude-plugin/plugin.json`, `skills/`, and `hooks/`, and no
canonical root manifest. This lets VS Code select its Claude parser and expand
`CLAUDE_PLUGIN_ROOT`. It contains the exact same shell script, with no fallback
summary or installation path embedded in it. Regenerate into a new directory
after plugin updates; exported copies do not update automatically.

Disable the marketplace Git Workflow instance in that workspace before enabling
the export to avoid duplicate skills or hooks. Reload the window, ensure
`chat.useHooks` is enabled and the workspace is trusted, then start a **new Local
agent session**. Inspect **Output → GitHub Copilot Chat Hooks**: the resolved
command should reference the exported directory, complete successfully, and emit
`hookSpecificOutput.additionalContext` with the expected branch. The first prompt
triggers `SessionStart`; merely installing a plugin does not run it. See the
[Local hooks reference](https://code.visualstudio.com/docs/agents/reference/hooks-reference#sessionstart).

This export is a local compatibility adapter, not a replacement marketplace
format. It does not modify VS Code binaries or settings automatically.

## Native checks without a model

The following checks were run on 2026-10-04:

| Client                 | Native check                                                     | Observed result                                | Limit                                                                     |
| ---------------------- | ---------------------------------------------------------------- | ---------------------------------------------- | ------------------------------------------------------------------------- |
| Copilot CLI 1.0.87     | `copilot --plugin-dir /path/to/plugins/git-workflow plugin list` | Discovers Git Workflow 0.9.1                   | No session hook execution                                                 |
| Claude Code 2.1.288    | `claude plugin validate /path/to/plugins/git-workflow`           | Passes with a warning for ignored `extensions` | Manifest validation only                                                  |
| Claude Code 2.1.288    | `claude plugin validate /path/to/export`                         | Passes                                         | No model/session execution                                                |
| Codex CLI 0.160.0      | Local marketplace add, plugin add, plugin list                   | Installs and enables 0.9.1                     | Does not demonstrate hook execution                                       |
| VS Code Server 1.140.0 | Runtime descriptor check and existing hook log                   | Confirms root-expansion defect                 | Export execution tested in shell; editor session still needs confirmation |

Use isolated client configuration directories for installation checks:

```bash
mkdir -p /tmp/git-workflow-codex-check
CODEX_HOME=/tmp/git-workflow-codex-check codex plugin marketplace add "$PWD" --json
CODEX_HOME=/tmp/git-workflow-codex-check codex plugin add git-workflow@ai-tooling --json
CODEX_HOME=/tmp/git-workflow-codex-check codex plugin list --json
```

Codex CLI 0.158.0 was previously observed to ignore Agent Plugins hooks. The
0.160.0 discovery check does not establish whether that runtime limitation is
fixed. Current [OpenAI packaging documentation](https://developers.openai.com/plugins/build/plugins)
also requires review and trust of non-managed plugin hooks before execution.
Keep static correctness, installation/discovery, hook trust, and actual session
execution as separate checks; do not declare native execution green from a plugin
list alone.
