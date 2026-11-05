---
name: worktree-set-up
description: Equip a repository with a self-contained Make contract for Git worktrees, with or without Docker. Use to install the targets, adapt an environment, verify its isolation, or repair a contract the session hook reports as incomplete.
---

# Worktree set-up

Install tooling that people, agents, and scripts use without this plugin. The plugin defines the [Make contract](references/make-contract.md); the repository owns its implementation. Use `documentation:documentation` to merge its instructions into the existing docs.

## 1. Audit the repository

Read the instructions, test commands, and Git base. Identify the ignored files the tests need and every resource a second checkout could modify. For Compose, apply the [isolation audit](references/compose-isolation.md), including:

- ordinary targets passing their own `-f`, `-p`, or `--env-file`;
- untracked Compose files of the main clone (`git status --ignored --short -- '*compose*'`): a worktree does not load them; a tracked `compose.override.yaml` changes the overlay name (see [Compose selection](references/compose-isolation.md#compose-selection));
- components with their own `compose.yaml` and `Makefile` (`backend/`, `frontend/`): see [split repositories](references/make-contract.md#split-repositories).

For a native environment, list dependencies, caches, ports, and test databases.

Done when each resource is assigned to the main clone, the worktree, or a read-only share. Keep any existing rule restricting worktrees until this set-up is verified.

## 2. Decide the adaptation

Present the files and decisions: base branch, limit, branch pattern, copying or installing dependencies, worktree location and IDE access, and each untracked override (carry its mounts into the template or ignore it). Get a decision on any change to existing resources, such as renaming the main clone's volumes. Reuse decisions the user already gave.

Docker is optional. The Git-only example has empty environment recipes; repository recipes can add native tools or services. The Symfony example covers tests and QA; the dev server and browser tests stay in the main clone.

## 3. Install the contract

- Copy [worktree.mk](assets/worktree.mk) and its helper [worktree.sh](assets/worktree.sh) to `.make/`, then include `.make/worktree.mk` from the root Makefile. The script becomes a repository helper, adaptable like any copied file.
- Adapt [worktree.conf](assets/worktree.conf) and copy it to `.worktree.conf`. Keep the personal `WT_HOME` out of it.
- When needed, write the `worktree-env-*` recipes. For Symfony/Compose, copy the files of [the adapter](assets/symfony/worktree-env.mk) to `.make/` and its [Compose template](assets/symfony/compose.worktree.tpl.yaml) next to `compose.yaml`. Include `.make/worktree-env.mk` after the contract, and `.make/worktree-compose.mk` in every other Makefile running `docker compose`. Bootstrap renders the overlay into the worktree's `compose.override.yaml`, so a bare `docker compose` there also stays private; git-ignore that file.
- Merge the [standalone instructions](assets/worktrees.md) into the repository guide, usually `docs/worktrees.md`, and add a short pointer to it from `AGENTS.md`. The skill stays an optional aid.
- For worktrees outside the workspace, make them reachable by the editor and the agent, with access to shared instructions. A workspace with several repositories keeps one contract per repository.

Done when the repository contains every executed file and `git ls-files --error-unmatch` succeeds for each: a global or local ignore rule must not exclude them silently. No target refers to a plugin cache or a personal path.

## 4. Verify without the plugin

In a temporary clone of the repository with the candidate files committed, without invoking any plugin file:

1. `make -n worktree-<target>` for the ten targets; `check`, `advise`, `list`, and `path` are read-only.
2. Run `worktree-advise`, create a verification branch, bootstrap it, and run a relevant test with the repository's usual target. Show that the test reads the worktree's code.
3. For Compose, compare the main project's container IDs before and after, check the resolved resources, and keep its data. Observe through the project's Make targets, then show that a bare `docker compose ps` in the worktree lists only its own project.
4. Force a failed repair: the marker disappears and `worktree-up` refuses. Repair, then check a new successful bootstrap.
5. Remove the verification worktree and its resources. Removal is allowed in this verification cycle only; no other worktree is removed.
6. Check the hook from the repository, a worktree, and the workspace: it only calls the read-only status and advice targets. Its absence changes none of the commands above.

Done when the applicable steps pass with no dependency on the installed plugin. A Compose configuration alone does not prove that tests or real isolation work; report these validations separately.
