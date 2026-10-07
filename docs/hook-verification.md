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

## Windows VS Code with WSL

When VS Code is installed on Windows and the hook runs in WSL, the editor can pass
a Windows plugin root such as `C:\Users\me\.vscode\agent-plugins\...`. Bash then
reports `No such file or directory`. Since 0.9.3, the Copilot adapter converts
drive-letter roots with `wslpath -u` and leaves POSIX roots unchanged.

Errors such as `set: -\r: invalid option` indicate that the shared script was
checked out with CRLF line endings. Since 0.9.4, a Git attribute keeps the script
at LF on Windows checkouts. Refresh an existing plugin installation to apply the
attribute; if needed, normalize `hooks/bash/git-repo-status.sh` to LF manually.

If the error persists:

1. Update the Git Workflow plugin and reload the window.
2. Check that `wslpath -u 'C:\Users'` works in the WSL shell.
3. Alternatively, install the plugin from inside WSL, for example with Copilot
   CLI, so its root is already a Linux path.

## Deterministic checks

Run `make validate test` or the full `make lint`. Tests execute the
actual configured commands from relocated packages with spaces and an unrelated
working directory, without GitLab or a model. They reject the wrong root variable,
absolute/cache paths, missing scripts, and quoting that prevents expansion or
splits the path.

The shared JSON output includes both top-level `additionalContext`, consumed by
[Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference), and
`hookSpecificOutput.additionalContext`, consumed by Claude, VS Code Local, and
Codex. Each runtime reads its own field.

These tests validate configuration and script execution. They do not prove that
a particular editor has discovered, enabled, trusted, and executed the hook.

## VS Code 1.141.0 and later

Use the canonical marketplace plugin on **VS Code 1.141.0 or a build containing
[upstream hook fix #338967](https://github.com/microsoft/vscode/pull/338967)**.
The fix expands and injects `PLUGIN_ROOT` for Agent Plugins hooks in Local
sessions. Both the desktop editor and the remote/WSL extension host must contain
the fix. The separate [MCP fix #338995](https://github.com/microsoft/vscode/pull/338995)
addresses server path handling.

On 1.140.0 the hook log showed `bash: /hooks/bash/git-repo-status.sh: No such file
or directory`, because the plugin root was not expanded. Git Workflow 0.9.1
provided a temporary Claude-format export for that runtime. That export and the
runtime-bundle inspection script have now been removed; the canonical package
keeps the same shared hook and the three client adapters.

### Switch back from an exported copy

After updating VS Code and its remote/WSL server:

1. Remove only the exported Git Workflow directory's entry from `chat.pluginLocations`.
2. Re-enable the canonical marketplace Git Workflow plugin in the workspace.
3. Reload the window and start a **new Local agent session** in a trusted workspace
   with `chat.useHooks` enabled.
4. Inspect **Output → GitHub Copilot Chat Hooks**. The command must reference the
   canonical installed plugin directory, complete successfully, and emit
   `hookSpecificOutput.additionalContext` with the expected repository and branch.
5. Once that check passes, delete the old exported directory if desired.

The first prompt triggers `SessionStart`; installing or enabling a plugin alone
does not prove execution. See the [Local hooks reference](https://code.visualstudio.com/docs/agents/reference/hooks-reference#sessionstart).
If the command still points to `/hooks/bash/git-repo-status.sh`, verify the remote
server's version and the active plugin instance. No automatic settings or cache
mutation is performed by this update.

## Native checks without a model

The following checks were run on 2026-10-04 against Git Workflow **0.9.1**, before
removing the temporary tools. This is historical evidence, not a native execution
check of 0.9.2 or a released VS Code 1.141.0 build.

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
