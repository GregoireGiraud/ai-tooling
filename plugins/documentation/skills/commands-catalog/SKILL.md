---
name: commands-catalog
description: "Maintain a repository's console command catalog in docs/tech/commands.md and decide between a one-shot command and a database migration. Use when adding, renaming, scheduling, or deleting a console command, writing a data backfill or repair, auditing one-shot commands due for deletion, or reviewing a merge request that touches a command."
---

# Commands catalog

Every console command an application ships is listed in one Markdown catalog, in the table for its category,
so one-shot commands are visible debt with a planned deletion instead of code nobody dares remove.
A command that is not in the catalog is a review finding.

Rules carry stable IDs (`CMD-xx`) so reviewers can cite them in merge request comments.
Framework-specific layout and syntax live in stack skills (for Symfony: `symfony-console-commands`).

## Rules

### CMD-01: Every command has one category

| Category  | Meaning                                                                    | Retirement |
| --------- | -------------------------------------------------------------------------- | ---------- |
| `cron`    | Runs on a schedule (Kubernetes CronJob, crontab, framework scheduler).     | None       |
| `ops`     | Permanent and run by hand: maintenance, diagnostics, recovery, reindexing. | None       |
| `oneShot` | Runs once per environment (or a bounded number of times), then is deleted. | Required   |

A command that "might be useful again someday" after its run is a `oneShot`; reuse is rare and
git history keeps it. A `oneShot` running on a schedule is a smell: either it is a `cron`, or the
schedule must be removed once it has done its work.

### CMD-02: One catalog per application

The catalog lives at `docs/tech/commands.md`, with one table per category (`## Cron`, `## Ops`,
`## One-shots`), so the category is the heading and needs no column. Detailed
per-command documentation is optional and reserved for complex `ops` commands; link it from the row.

### CMD-03: Required columns

| Table     | Columns                             |
| --------- | ----------------------------------- |
| `cron`    | Command, Purpose, Added             |
| `ops`     | Command, Purpose, Added             |
| `oneShot` | Command, Purpose, Retirement, Added |

| Column     | Content                                                            |
| ---------- | ------------------------------------------------------------------ |
| Command    | Command name exactly as invoked                                    |
| Purpose    | What it does, in one sentence a newcomer understands               |
| Retirement | A date or a verifiable condition (one-shots only)                  |
| Added      | Date the command reached the default branch, with a link to its MR |

`cron` and `ops` commands are permanent, so they carry no retirement column. Repositories may add
columns (domain, schedule, environments run in, ran in production on, owner, ticket). Optional
columns may be left empty; required columns may not. Review-time columns such as a keep or remove
decision are temporary: drop them once the decisions are applied.

`Added` tells a reader how long a `oneShot` has been waiting. For an existing command, find the
first commit with `git log --reverse -S <command-name>` and ask the forge which merged MR contains
it. Link the commit when no MR does.

A good retirement condition is observable by someone else: "after it ran in production",
"once 1.25.0 is deployed everywhere", "2026-12-31". "Later" or "TBD" are invalid.

### CMD-04: Update the catalog in the same merge request

The merge request that adds, renames, re-categorizes, schedules, or deletes a command updates the
catalog row in the same diff. When a deployment must run, schedule, or unschedule a command, the
same merge request adds that step to the upcoming deployment note (see the `deployment-notes` skill).

### CMD-05: A one-shot is deletable in one move

A `oneShot` lives where deleting it is one file or one folder (exact layout per stack skill).
Nothing outside that location references it, and production code is not modified only to serve it:
queries, mappers, and helpers it needs live next to it. Once its retirement condition is met,
deleting the location and its catalog row is the whole cleanup.

### CMD-06: Migration or one-shot

Choose a **database migration** when the data change is pure SQL, fast enough for deployment,
deterministic, and reversible. Choose a **`oneShot` command** when it needs application services
or external APIs, processes large volumes in batches, runs long, or must run only after a flag is
switched on or an operator decides.

Every change applied to a production database is a committed artifact (a migration or a command)
referenced by the deployment note. Hand-written SQL run in production without a committed artifact
is out of process, including reverts; revert migrations with the migration tool's down path.

## Procedures

### Add a command

1. Pick the category (CMD-01) and, for data changes, confirm a command beats a migration (CMD-06).
2. Create `docs/tech/commands.md` from the template below if it does not exist.
3. Add the row with every required column (CMD-03).
4. If a deployment must run or schedule it, add the step to `docs/deployments/next.md`.

Done when the row is complete and the deployment note lists every deployment step the command needs.

### Delete a command

1. Search the repository and its deployment configuration (schedules, infrastructure-as-code values,
   Makefiles, CI, docs) for every reference to the command name.
2. Delete the command location (CMD-05) and the row.
3. If it was scheduled, add the unscheduling step to `docs/deployments/next.md`.

Done when a search for the command name returns no hit outside deployment notes and historical release notes.

### Audit the catalog

1. List every command the application registers and diff it against the catalog. Report
   unregistered commands, stale rows, and commands whose category looks wrong.
2. List `oneShot` rows whose retirement date has passed or whose condition looks met.
3. List schedules that run a `oneShot`.

Done when every registered command has exactly one row and every overdue row is reported.

## Template

```markdown
# Console commands

Rules: [commands-catalog](https://gitlab.com/GregoireGiraud/ai-tooling/-/blob/main/plugins/documentation/skills/commands-catalog/SKILL.md)

## Cron

| Command | Purpose | Added |
| ------- | ------- | ----- |

## Ops

| Command | Purpose | Added |
| ------- | ------- | ----- |

## One-shots

| Command | Purpose | Retirement | Added |
| ------- | ------- | ---------- | ----- |
```
