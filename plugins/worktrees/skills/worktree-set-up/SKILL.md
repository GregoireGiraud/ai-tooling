---
name: worktree-set-up
description: Make a repository worktree-ready so parallel Git worktrees each run a private Docker Compose stack beside the main clone. Use when adding worktree support to a project, when the worktree skill or session hook reports a repository as not worktree-ready, or when auditing a Compose setup for collisions between checkouts.
---

# Worktree set-up

A **worktree-ready** repository commits four things; the `worktree` skill's script drives them from the main clone:

1. **Isolation**: a Compose setup where a second checkout cannot touch the main stack. Containers, networks, volumes, and ports scoped by project; a generated override renames the project per worktree.
2. **Make targets** `worktree-bootstrap`, `worktree-up`, `worktree-down`, `worktree-rm` in the root `Makefile`, receiving `WT_DEST` (worktree folder) and `WT_PROJECT` (its Compose project name).
3. **`.worktree.conf`** at the root: the readiness marker and the team's settings.
4. **Agent instructions**: a short section pointing to the `worktree` skill.

Scope: tests and QA in worktrees. The dev server, browser, and end-to-end tests stay in the main clone.

## 1. Audit

Read-only. With the main clone's stack running, inventory every Compose project (root and component folders) against [Compose isolation](references/compose-isolation.md):

- each service: needed by tests and QA, or main-clone-only (web server, mail catcher, consumers, dev server);
- each **collision source** in the reference table, checked yes or no per service;
- the git-ignored files the stack needs (`git status --ignored --short`): dependencies, local env files, generated config;
- build contexts, how the test database is prepared today, and any existing `compose.override.yaml` usage.

Done when every service is classified and every collision source has a yes or no for it.

## 2. Propose

Present the change set, grouped as the four parts above, and get the user's decision on:

- compose edits with a blast radius: dropping `container_name` breaks `docker exec <name>` callers; dropping a top-level `name:` or a volume `name:` renames the main clone's volumes and loses their data;
- dependencies: copy from the main clone or install in the container ([trade-offs](references/make-contract.md#dependencies));
- `.worktree.conf` values: base branch, worktree limit, branch pattern.

Prefer fixing `compose.yaml` itself; the override then only renames the project and switches off main-clone-only services. Fall back to override-only isolation where the user rejects a compose edit.

## 3. Apply

Write the compose edits, the override template, the Make targets, and `.worktree.conf` from [the Make contract](references/make-contract.md). Git-ignore the rendered override. In the repository's agent instructions (`AGENTS.md` or its equivalent), replace any rule against worktrees with:

```markdown
## Worktrees

This repository is worktree-ready. Before the first edit of a task, use the `worktree` skill: it decides between the main clone and a worktree, and gives each worktree an isolated Docker stack.
```

## 4. Verify

Run a tracer bullet from the main clone, with its stack up:

1. Record the main project's container IDs: `docker ps -q --filter label=com.docker.compose.project=<main project>`.
2. `worktree.sh create wt-smoke`, then `docker compose config` inside it: the worktree project name, no `container_name`, no published ports, no external network.
3. `worktree.sh up wt-smoke`, then one fast test inside the worktree with its usual Make target: green.
4. The main container IDs are unchanged and running; the main app still answers.
5. `worktree.sh rm wt-smoke --force` and `git branch -D wt-smoke`: no container or volume left with the worktree project label.

Done when all five hold. A failure is a set-up defect: fix it and rerun the whole bullet.

Report what was committed, the decisions taken, and the residual risks (for example a fixed project name that keeps unbootstrapped worktrees unsafe).
