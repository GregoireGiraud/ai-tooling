# Compose isolation

This adaptation is optional and needs Docker Compose 2.24.4+ for `!override`. The [Make contract](make-contract.md) also works with native tools or Git alone.

## Audit

| Resource                            | Risk                                      | Adaptation                                                                                                |
| ----------------------------------- | ----------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `container_name`                    | Global name shared with the main clone    | `container_name: !reset null` in the overlay                                                              |
| Published ports                     | Host port collision                       | `ports: !reset []` on the worktree's services                                                             |
| External or globally named network  | Shared DNS aliases                        | Attach services to the private default network; reset the inherited `name` and `external` of that network |
| Named or external volume            | Data shared with the main clone           | Reset `name` and `external` explicitly, then check the resolved name                                      |
| Writable host storage               | Writes into the main clone's files        | Use a path inside the worktree; intended shares must be read-only                                         |
| Built image without `image:`        | Image name differs per project            | Pick a reusable image name; build images from the main clone                                              |
| URLs and host names                 | Calls to the main clone's database or API | Point at private services, or mock the dependency in tests                                                |
| Development-only services           | Web server, mail catcher, consumers       | `profiles: [main-clone-only]` in the overlay; check `depends_on` of kept services                         |
| Untracked Compose files of the main | Mounts or settings missing in a worktree  | Carry the needed mounts into the template, read-only, or ignore them explicitly                           |

### Reset inherited properties

Omitting a property in an overlay does not clear it. A base volume `name: main-data, external: true` stays shared if the overlay only declares `{}`. The [template](../assets/symfony/compose.worktree.tpl.yaml) uses:

```yaml
volumes:
  postgres-data:
    name: !reset null
    external: !reset false
```

Check `docker compose config`: the name starts with the worktree project and the volume is no longer external. Avoid renaming the main clone's volumes to prepare worktrees; that requires a decision about its existing data.

### Development-only services

Profile them out in the overlay rather than in the main `compose.yaml`: the main clone keeps its usual `docker compose up`. A profiled-out service leaves the resolved model, and so does an external network only it used. Kept services must not `depends_on` it: reset their `depends_on` or list only kept services.

### Untracked overrides of the main clone

In a worktree, the selection `COMPOSE_FILE=compose.yaml:compose.worktree.yaml` disables the automatic loading of `compose.override.yaml`. That file is often git-ignored, so absent from the worktree anyway. When tests depend on it, for example a locally developed package mounted into the container, carry the mount into the template with the `__MAIN__` placeholder, which bootstrap renders as the main clone's absolute path:

```yaml
services:
  app:
    volumes:
      - __MAIN__/../packages/example:/packages/example:ro
```

The validator accepts read-only binds outside the worktree and rejects writable ones.

## Symfony example

Copy `worktree-env.mk`, `worktree-compose.mk`, `worktree-compose.sh`, and `worktree-compose-check.py` from `assets/symfony/` to `.make/`. Copy `compose.worktree.tpl.yaml` next to `compose.yaml`. Adapt the `app`, `db`, and `web` services, the volumes, and the variables at the top of `worktree-env.mk` before adoption. Include `.make/worktree-env.mk` after `.make/worktree.mk`.

Bootstrap copies missing `WT_COPY` entries, renders `compose.worktree.yaml`, then checks the resolved configuration. Git-ignore that generated file. The validator examines every service of the resolved model, activated profiles included, and every volume and network declaration. It rejects ports, fixed names, shared networks, unscoped volumes, and writable storage outside the worktree. Copied dependencies can lag the lockfile; the project's recipe must install what tests need.

In a linked worktree, `worktree-compose.mk` exports `COMPOSE_FILE=compose.yaml:compose.worktree.yaml` and clears an inherited project name, so ordinary recipes running `docker compose` use the same overlay. A missing overlay fails instead of reaching the main clone. Include that file in every Makefile running `docker compose`, component Makefiles included.

Audit recipes passing their own `-f`, `-p`, `--env-file`, or a container name: these options bypass the selection. Check sub-Makefiles and fixture or migration commands too. A control test must show that the usual target uses the worktree's files and database.

`worktree-up` reuses images without rebuilding. It first requires the tracked content of each `WT_IMAGE_CONTEXTS` folder to match the main clone's commit, with no local change on either side; ignored files such as certificates or shell history never count. It then waits for PostgreSQL and runs the test database target. Leave `WT_DB_SERVICE` or `WT_TEST_DB_TARGET` empty to skip either, for example for a frontend component; adapt the wait for another database. Dev servers and browser tests stay in the main clone in this example.
