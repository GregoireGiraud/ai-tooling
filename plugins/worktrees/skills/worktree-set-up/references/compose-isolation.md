# Compose isolation

Two checkouts of one repository share the Docker daemon. Anything named globally is shared, and
a shared name is a collision: the worktree's `docker compose up` recreates, joins, or overwrites
the main clone's resources. The worktree's override always sets a distinct project name; every
row below is a resource that escapes the project name.

## Collision sources

| Source                                                  | Symptom in a worktree                                                     | Fix in `compose.yaml` (preferred)                                   | Fallback in the override                                        |
| ------------------------------------------------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------------- | --------------------------------------------------------------- |
| `container_name`                                        | Conflict, or the main container is replaced                               | Remove it; callers use `docker compose exec <service>`              | `container_name: !reset null`                                   |
| Published host port                                     | `port is already allocated`                                               | `"${APP_PORT:-8080}:80"`, or publish only on entry services         | `ports: !reset []`                                              |
| External or shared network                              | Duplicate DNS aliases: the main app may resolve `db` to the worktree's db | Attach only entry services (web server) to the shared network       | `networks: !override [default]`, entry services switched off    |
| Volume with `name:` or `external: true`                 | Both stacks write the same database files                                 | Drop the `name:` (ask: the main clone's volume is renamed)          | Redeclare the volume without `name:`                            |
| Built service without `image:`                          | `--no-build` fails: the image is named `<project>-<service>`              | Add `image: <repository>-<service>` so every checkout reuses it     | `image:` set to the main clone's image name                     |
| Host or URL in env pointing at the main stack           | Tests run against the main database or API                                | Point at the service name (`DB_HOST=db`), not an alias or container | `environment:` override with the service name                   |
| Bind mount outside the repository (`../../shared`)      | Resolves next to the worktree: missing or wrong folder                    | Variable with a default (`${SHARED_DIR:-../shared}`)                | Absolute path to the main clone's folder, rendered by bootstrap |
| Fixed top-level `name:`, or Compose files in subfolders | An unbootstrapped worktree runs as the main project                       | None without renaming the main project; the override covers it      | `name: __PROJECT__` (always present)                            |
| Service depending on a switched-off one (`depends_on`)  | `depends on undefined service`                                            | Make the dependency optional for tests                              | `depends_on: !reset []` on the remaining service                |

`!reset` and `!override` need Docker Compose 2.24 or later. When `compose.yaml` redefines the
`default` network itself as external, redefine `default` as a plain network in the override and
check the result with `docker compose config`.

The last-but-one row is the residual risk: when the project name comes from a fixed `name:` or
from a component folder such as `backend/`, a worktree created by another tool runs as the main
project until bootstrapped. The session hook and `worktree.sh list` flag such worktrees.

## Override template

Committed next to the Compose file (for example `compose.worktree.tpl.yaml`), rendered by
`worktree-bootstrap` into the worktree as `compose.override.yaml`, which Compose loads
automatically. Keep only the rows the audit answered yes to.

```yaml
# Rendered into a worktree by `make worktree-bootstrap`; never used in the main clone.
name: __PROJECT__

services:
  app:
    networks: !override [default]
    environment:
      DB_HOST: db
  db:
    ports: !reset []
  web:
    profiles: [main-clone-only]
  mailer:
    profiles: [main-clone-only]
```

Add `compose.override.yaml` to `.gitignore`. When the project already uses that file for
local settings, render `compose.worktree.yaml` instead and pass
`-f compose.yaml -f compose.worktree.yaml` in every worktree target. Plain `docker compose` in
the worktree is then no longer isolated: say so in the agent instructions.
