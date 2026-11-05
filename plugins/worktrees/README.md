# Worktrees

**Version: 0.3.0** | [ai-tooling marketplace](../..)

Give each repository a self-contained Make contract to run parallel Git worktrees, with or without Docker.

## Components

| Name                                                | Type  | Description                                                    |
| --------------------------------------------------- | ----- | -------------------------------------------------------------- |
| [worktree-set-up](skills/worktree-set-up/SKILL.md)  | Skill | Install the Make contract in a repository and verify it        |
| [worktree](skills/worktree/SKILL.md)                | Skill | Decide between main clone and worktree, then drive the targets |
| [Codex hook](com.openai/hooks.json)                 | Hook  | Declare the worktree summary for a compatible Codex client     |
| [Copilot hook](com.github.copilot/hooks/hooks.json) | Hook  | Summarize worktrees at Copilot session start                   |
| [Claude hook](hooks/hooks.json)                     | Hook  | Summarize worktrees at Claude Code session start               |
| [worktree-status](hooks/bash/worktree-status.sh)    | Hook  | Shared script: discover repositories and read their status     |

`worktree-set-up` copies the contract files into the repository: the ten `worktree-*` targets, their
local helper, an optional Symfony/Compose adapter, and standalone instructions. They are described in
the [Make contract](skills/worktree-set-up/references/make-contract.md) and are not plugin components.

## Responsibilities

The plugin defines the contract and guides its installation. The repository owns the targets, their
helpers, `.worktree.conf`, and its instructions. People, other agents, and scripts use the same targets
without the plugin; no copied file refers to the plugin cache.

## Session hook

The hook looks at the session repository, or at repositories up to two levels below a workspace folder
(at most 20, within a 500 ms budget). For a repository with `.worktree.conf`, it runs
`make worktree-check` followed by `make worktree-advise` in the main clone: **this executes the repository's own Makefile at session
start, without user action**, so install the plugin only where you trust the repositories you open.
The supplied `worktree-check` helper uses only local Git references; it does not call GitLab or fetch.
It suggests cleanup only when the tracked remote branch is absent locally and HEAD is included in
the base. Squash merges or stale references can leave the result uncertain; explicit `worktree-list`
and `worktree-prune` still consult GitLab. Already equipped repositories must update their copied
helper to adopt this behavior.
For a repository without the contract that has linked worktrees and a Compose file, it warns from Git
data alone. Discovery, Git inspection, status and advice share the same 500 ms budget. If the global limit is
reached, the hook returns a timeout diagnostic rather than a partial result. A failed target is reported without
discarding the other target's output. Checkout advice is a snapshot, not a reservation: rerun
`worktree-advise` before starting a new task. It never creates, bootstraps, starts, or removes anything.

## Requirements

The standalone contract needs GNU Make, Bash 4+, Git 2.31+, Python 3.9+, and common Linux or WSL
utilities. `glab` is optional: without it, prune decisions rely on Git references. The hook also needs
GNU `timeout`.

The [Symfony/Compose example](skills/worktree-set-up/references/compose-isolation.md) needs Docker
Compose 2.24.4+ and images built from the main clone. Docker belongs to that example, not to the contract.

## History

### v0.3.0

- Show repository status followed by checkout advice at session start, within a 500 ms global time budget.
- Keep the status output when advice is unavailable and report each target failure independently.
- Keep session status local to Git; reserve GitLab lookups for explicit list and prune commands.
- Reduce the default recent Git activity window to 30 seconds; keep legacy minute-based configurations supported.

### v0.2.0

- Render the Compose overlay as the worktree's `compose.override.yaml`, so a bare `docker compose`
  typed in a worktree reaches its private project instead of the main clone's containers.
- Refuse to bootstrap an overlay that is tracked or not git-ignored, and document the alternative
  name for repositories that track their own `compose.override.yaml`.

### v0.1.0

- Add the self-contained Make contract with copyable examples, the two skills, and the status hook for the three clients.
