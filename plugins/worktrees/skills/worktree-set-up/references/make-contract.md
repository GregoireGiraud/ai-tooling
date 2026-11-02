# Make contract

`worktree.sh` runs `make -C <main clone> <target> WT_DEST=<worktree> WT_PROJECT=<name> WT_BRANCH=<branch>`.
The recipes run in the main clone and act on `WT_DEST`. Each target must:

- refuse an empty `WT_DEST`, or one equal to the main clone: `cd "$(WT_DEST)" && docker compose down --volumes` with an empty path destroys the main stack's volumes;
- be safe to rerun: `bootstrap` repairs a half-built worktree and adopts one created by another tool.

## Single Compose project

Recipe lines start with a tab in the real `Makefile`; Markdown formatting shows spaces.

```make
## —— Worktrees: called from the main clone by worktree.sh ————————————————
## WT_DEST: worktree folder. WT_PROJECT: its Compose project name.
WT_COPY := vendor node_modules .env.local
WT_GUARD = @test -n "$(WT_DEST)" && test -n "$(WT_PROJECT)" && test "$$(cd "$(WT_DEST)" && pwd -P)" != "$$(pwd -P)" \
 || { echo "WT_DEST and WT_PROJECT are set by worktree.sh: use it."; exit 1; }
WT_ISOLATED = @test -f "$(WT_DEST)/compose.override.yaml" || { echo "$(WT_DEST) is not bootstrapped."; exit 1; }

.PHONY: worktree-bootstrap worktree-up worktree-down worktree-rm
worktree-bootstrap: ## Copy git-ignored files into a worktree and isolate its Compose project
 $(WT_GUARD)
 @for f in $(WT_COPY); do \
  if [ -e "$$f" ] && [ ! -e "$(WT_DEST)/$$f" ]; then cp -a "$$f" "$(WT_DEST)/$$f"; fi; \
 done
 sed 's#__PROJECT__#$(WT_PROJECT)#g' compose.worktree.tpl.yaml > "$(WT_DEST)/compose.override.yaml"

worktree-up: ## Start a worktree's private stack and prepare its test database
 $(WT_GUARD)
 $(WT_ISOLATED)
 @diff -rq docker "$(WT_DEST)/docker" >/dev/null || { echo "docker/ differs from the main clone: images cannot be rebuilt from a worktree."; exit 1; }
 cd "$(WT_DEST)" && docker compose up -d --no-build --wait app db
 $(MAKE) -C "$(WT_DEST)" db-test-reset

worktree-down: ## Remove a worktree's containers, keep its volumes
 $(WT_GUARD)
 $(WT_ISOLATED)
 cd "$(WT_DEST)" && docker compose down

worktree-rm: ## Remove a worktree's containers and volumes
 $(WT_GUARD)
 $(WT_ISOLATED)
 cd "$(WT_DEST)" && docker compose down --volumes --remove-orphans
```

Adapt the service list, the build-context folder, and the test database target to the project.
`--wait` returns once services are running or healthy; without healthchecks, poll the database
(`pg_isready`, `mysqladmin ping`) before preparing it. Install dependencies inside the container
when the copy is skipped (`test -d vendor || composer install`).

## Several Compose projects

When components have their own Compose file (`backend/`, `frontend/`), the root targets
delegate, and each component `Makefile` holds the single-project targets above:

```make
WT_COMPONENTS := backend frontend

.PHONY: worktree-bootstrap worktree-up worktree-down worktree-rm
worktree-bootstrap worktree-up worktree-down worktree-rm: ## Delegate worktree targets to each component
 @test -n "$(WT_DEST)" || { echo "WT_DEST is set by worktree.sh: use it."; exit 1; }
 @for c in $(WT_COMPONENTS); do \
  $(MAKE) -C $$c $@ WT_DEST="$(WT_DEST)/$$c" WT_PROJECT="$(WT_PROJECT)-$$c" || exit 1; \
 done
```

Separate project names keep `--remove-orphans` from crossing components.

## Dependencies

| Strategy             | Cost                                                     | Use when                                        |
| -------------------- | -------------------------------------------------------- | ----------------------------------------------- |
| Copy from main clone | Disk per worktree; instant on copy-on-write file systems | Installs are slow or need credentials           |
| Install in container | Network and time at each `worktree-up`                   | Dependencies are small, or lockfiles often move |

Copy-on-write: `cp -a --reflink=auto` on Linux (Btrfs, XFS), `cp -ac` on macOS (APFS); a plain
copy elsewhere. A copied dependency folder can lag the worktree's lockfile: the test run reveals
it, and an install inside the container fixes it.

## `.worktree.conf`

`KEY=value` lines, never sourced. Environment variables of the same name override it.

```ini
# Worktree-ready marker, read by the worktree skill.
# Base of new branches (default: origin/HEAD).
WT_BASE=origin/main
# Worktrees at once: each holds its own dependencies, containers, and database.
WT_MAX=3
# Branch names accepted by `worktree.sh create`.
WT_BRANCH_PATTERN=^[a-z0-9][a-z0-9/-]*$
```

| Key                 | Default                                   | Meaning                                                                 |
| ------------------- | ----------------------------------------- | ----------------------------------------------------------------------- |
| `WT_BASE`           | `origin/HEAD`                             | Start point of new branches; its branch is where pulls are not "work"   |
| `WT_MAX`            | `3`                                       | Linked worktrees allowed, whoever created them                          |
| `WT_BRANCH_PATTERN` | `^[a-z0-9][a-z0-9._/-]*$`                 | Extended regex for `create`                                             |
| `WT_BUSY_PATTERN`   | Common test, lint, and type-check runners | Extended regex matched against processes of the main clone's containers |
| `WT_ACTIVE_MINUTES` | `30`                                      | Recent `HEAD` movement off the base branch that marks the clone busy    |

`WT_HOME` (default `~/worktrees`) is personal: set it in the environment, not in this file.
Worktrees go to `$WT_HOME/<repository>/<branch>`; keep `WT_HOME` outside editor workspaces so
searches do not index every checkout.
