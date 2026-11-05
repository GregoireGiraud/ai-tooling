# Make contract

The ten public targets belong to the repository. The [copied instructions](../assets/worktrees.md) describe their standalone use. A project may replace the example as long as it keeps the behaviour below.

## Public interface

| Target                             | Expected behaviour                                                                         |
| ---------------------------------- | ------------------------------------------------------------------------------------------ |
| `worktree-check`                   | Summarize local Git state, prunable work, and missing bootstraps, without GitLab or fetch  |
| `worktree-advise`                  | Advise `FREE` or `BUSY`, without reserving or modifying the checkout                       |
| `worktree-create WT_BRANCH=...`    | Create then bootstrap the worktree, without starting its services                          |
| `worktree-bootstrap WT_BRANCH=...` | Bootstrap or repair; `WT_PATH=...` adopts a worktree created by another tool               |
| `worktree-up WT_BRANCH=...`        | Require a valid bootstrap, then start the environment                                      |
| `worktree-down WT_BRANCH=...`      | Stop that environment, keeping its data                                                    |
| `worktree-rm WT_BRANCH=...`        | Remove environment and worktree, keep the branch; refuse local changes unless `WT_FORCE=1` |
| `worktree-list`                    | List worktrees, their MR, bootstrap state, and why each is kept                            |
| `worktree-prune WT_DRY_RUN=1`      | Preview cleanup without touching references, records, folders, or resources                |
| `worktree-path WT_BRANCH=...`      | Print the existing or planned path, without creating a folder                              |

Each target carries a `##` comment so the usual `make help` lists it, provided `help` scans `$(MAKEFILE_LIST)` rather than only the first Makefile. Parameters are prefixed with `WT_` because Make exports them to every recipe of the repository.

Without `WT_DRY_RUN=1`, `worktree-prune` fetches, then removes clean, managed worktrees whose work is done, with their local branch. A failed fetch stops the cleanup. A merged or closed MR allows removal only when its last SHA equals the local HEAD. Without usable MR data, the remote branch must be deleted and HEAD merged into the base, so a squash may need a manual decision. `rm` and `prune` stay user-requested actions.

## Standalone example

Copy `assets/worktree.mk` and `assets/worktree.sh` to `.make/`, then include the first from the root Makefile. The Makefile exposes the contract; its local helper carries the shared Git operations and is never called from the plugin cache. The ten targets work after the copy, without skills or hook.

The optional recipes `worktree-env-bootstrap`, `worktree-env-up`, `worktree-env-down`, and `worktree-env-rm` adapt the environment. Left empty, they suit a Git-only workflow. `worktree-env-busy` may print an activity reason, for example native tests running; empty output means nothing detected. It must stay read-only.

Environment recipes run from the main clone and receive:

| Parameter   | Meaning                                                            |
| ----------- | ------------------------------------------------------------------ |
| `WT_DEST`   | Absolute path of the target worktree                               |
| `WT_ID`     | Stable environment identity, distinct for any two linked worktrees |
| `WT_BRANCH` | Current branch of the worktree                                     |

They must refuse an empty destination, the main clone, and a worktree of another repository, and be safe to rerun. Bootstrap first invalidates its marker and rewrites it only after success. The example derives identities from the worktree's own Git metadata, so renaming its branch keeps its resources. Folder names also carry a digest, so `feat/a`, `feat-a`, `a.b`, and `a-b` never collide.

## Split repositories

A repository whose components each have a `compose.yaml` and a `Makefile` (`backend/`, `frontend/`) keeps **one** contract at its root: one `.worktree.conf`, one set of `worktree-*` targets, one worktree per branch. Extension points, to adapt rather than a turnkey implementation:

1. **Environment recipes delegate per component.** The Symfony adapter handles one Compose folder, given by `WT_COMPOSE_DIR`. The root recipes call it once per component:

   ```make
   include .make/worktree.mk

   worktree-env-bootstrap worktree-env-up worktree-env-down worktree-env-rm:
    @$(MAKE) -f .make/worktree-env.mk $@ WT_COMPOSE_DIR=backend
    @$(MAKE) -f .make/worktree-env.mk $@ WT_COMPOSE_DIR=frontend WT_SERVICES=node WT_DB_SERVICE= WT_TEST_DB_TARGET= WT_COPY=node_modules
   ```

   Recipe lines start with a tab in a real Makefile.

2. **One Compose project per component.** The adapter names it `<WT_ID>-<folder>`, so `--remove-orphans` never removes the other component's containers. Its relative paths resolve from the component folder.
3. **One template per component**, next to its `compose.yaml`. Read-only mounts outside the component (`../shared`) stay valid: the writable boundary is the whole worktree.
4. **Each component Makefile includes `../.make/worktree-compose.mk`**, so its ordinary targets (`make test` from `backend/`) select the worktree overlay. Detection uses `git rev-parse`, which works from any subfolder.
5. **Advise per component.** `worktree-env-busy` can concatenate the activity of each component's containers.

## Configuration

`.worktree.conf` holds `KEY=value` lines, parsed as data and never sourced. Process environment wins over the file, then defaults apply.

| Key                 | Default                   | Meaning                                                                       |
| ------------------- | ------------------------- | ----------------------------------------------------------------------------- |
| `WT_BASE`           | `origin/HEAD`             | Base of new branches                                                          |
| `WT_MAX`            | `3`                       | Maximum linked worktrees besides the main one, external ones included         |
| `WT_BRANCH_PATTERN` | `^[a-z0-9][a-z0-9._/-]*$` | Branch names accepted by `worktree-create`                                    |
| `WT_ACTIVE_SECONDS` | `30`                      | Recent HEAD activity in seconds off the base branch that marks the clone busy |
| `WT_GLAB_TIMEOUT`   | `3`                       | MR lookup timeout, in seconds                                                 |

`WT_HOME` is personal and set in the environment. By default, folders live under `~/worktrees/<repository>/<normalized-branch>-<digest>`. Choose a location the IDE and allowed tools can reach. `.worktree.conf` marks adoption; its presence does not replace verifying the contract.

`WT_ACTIVE_SECONDS` takes precedence over the legacy `WT_ACTIVE_MINUTES` key. Existing minute-based
configurations remain supported when the seconds key is absent. To adopt the 30-second default in an
already equipped repository, update its copied helper and replace `WT_ACTIVE_MINUTES=30` with
`WT_ACTIVE_SECONDS=30` in its configuration.
