# Worktrees

**Version: 0.1.0** | [ai-tooling marketplace](../..)

Run parallel Git worktrees, each with a private Docker Compose stack, from the main clone.

## Components

| Name                                                | Type   | Description                                                                   |
| --------------------------------------------------- | ------ | ----------------------------------------------------------------------------- |
| [worktree-set-up](skills/worktree-set-up/SKILL.md)  | Skill  | Make a repository worktree-ready: Compose isolation, Make targets, and config |
| [worktree](skills/worktree/SKILL.md)                | Skill  | Decide between main clone and worktree; create, start, list, and prune        |
| [worktree.sh](skills/worktree/scripts/worktree.sh)  | Script | Lifecycle commands driven from the main clone                                 |
| [Codex hook](com.openai/hooks.json)                 | Hook   | Declare the worktree summary for a compatible Codex client                    |
| [Copilot hook](com.github.copilot/hooks/hooks.json) | Hook   | Summarize worktrees at Copilot session start                                  |
| [Claude hook](hooks/hooks.json)                     | Hook   | Summarize worktrees at Claude Code session start                              |
| [worktree-status](hooks/bash/worktree-status.sh)    | Hook   | Shared script for the client adapters                                         |

## How it fits together

The project commits its isolation, bootstrap, and teardown; the plugin owns the lifecycle.

| Owner   | What                                                                                                |
| ------- | --------------------------------------------------------------------------------------------------- |
| Project | `.worktree.conf`, `worktree-*` Make targets, Compose override template, agent instructions          |
| Plugin  | `worktree.sh` (`advise`, `create`, `up`, `list`, `prune`...), session hook, usage and set-up skills |
| User    | `WT_HOME` (default `~/worktrees`), prune decisions                                                  |

The session hook stays silent unless a repository is worktree-ready, or has linked worktrees
without being ready. It names the exact `advise` command to run before the first edit, flags
prunable worktrees and worktrees created by other tools that were never bootstrapped, and never
changes anything.

## Requirements

Bash, Git 2.31 or later, Python 3, and Docker Compose 2.24 or later. `glab` is optional: with
it, prune decisions use MR state; without it, they rely on deleted remote branches merged into
the base. GNU `timeout` bounds the hook; it runs from a Linux or WSL shell.

## History

### v0.1.0

- Add the `worktree-set-up` and `worktree` skills, the `worktree.sh` lifecycle script, and the session hook.
