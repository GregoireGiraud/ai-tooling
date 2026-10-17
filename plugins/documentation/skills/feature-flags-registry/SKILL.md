---
name: feature-flags-registry
description: "Maintain a repository's feature flag registry in docs/tech/feature-flags.md. Use when adding, changing, or removing a feature flag, classifying a toggle as release or ops, auditing flags that are overdue for retirement, or reviewing a merge request that touches a flag."
---

# Feature flags registry

Every feature flag a repository reads is listed in one Markdown registry, so anyone can answer
"which flags exist, why, and when do the temporary ones go away?" without asking around.
A flag that is not in the registry is a review finding.

Rules carry stable IDs (`FF-xx`) so reviewers can cite them in merge request comments.

## Rules

### FF-01: Classify before you add

A **feature flag** is a switch that turns application behavior on or off without a code change.
Every flag has exactly one kind:

| Kind      | Meaning                                                                        | Retirement |
| --------- | ------------------------------------------------------------------------------ | ---------- |
| `release` | Temporary. Ships code dark, or rolls a feature out environment by environment. | Required   |
| `ops`     | Permanent. Kill switch, integration toggle, maintenance mode.                  | None       |

These are configuration, and stay out of the registry: URLs, credentials, timeouts, batch sizes,
environment identity, and per-entity product settings stored in the database.

When unsure between `release` and `ops`, ask: "Will this switch still exist once the feature is
fully live everywhere?" No means `release`.

### FF-02: One registry per repository

The registry lives at `docs/tech/feature-flags.md`, with one table per kind (`## Release flags`,
`## Ops flags`), so the kind is the heading and needs no column. A flag read
under several names (for example `CONTACT_MERGE_ENABLED` and `PUBLIC_CONTACT_MERGE_ENABLED`) is one
row listing every name, because they retire together.

### FF-03: Required columns

| Table     | Columns                          |
| --------- | -------------------------------- |
| `release` | Flag, Purpose, Retirement, Added |
| `ops`     | Flag, Purpose, Added             |

| Column     | Content                                                         |
| ---------- | --------------------------------------------------------------- |
| Flag       | Variable name(s) exactly as read by the code                    |
| Purpose    | What the flag gates, in one sentence a newcomer understands     |
| Retirement | A date or a verifiable condition (release flags only)           |
| Added      | Date the flag reached the default branch, with a link to its MR |

`ops` flags are permanent, so they carry no retirement column. Repositories may add columns
(per-environment values, owner, ticket, notes). Optional columns may be left empty; required
columns may not. Review-time columns such as a keep or remove decision are temporary: drop them
once the decisions are applied.

A good retirement condition is observable by someone else: "after vCard import is live for every address book",
"2026-12-31", "once 1.25.0 is in production for two weeks". "Later" or "TBD" are invalid.

`Added` tells a reader how long a `release` flag has been waiting. For an existing flag, find the first commit with
`git log --reverse -S <FLAG>` and ask the forge which merged MR contains it. Link the commit when no MR does.

### FF-04: Update the registry in the same merge request

The merge request that adds, renames, re-scopes, or removes a flag updates the registry row in the
same diff. The same merge request adds a line to the upcoming deployment note
(see the `deployment-notes` skill) with the values to set or delete per environment.

### FF-05: Retire on time

When a `release` flag's retirement date passes or its condition is met, removing it is due work:
delete the flag reads, the dead branch, its tests, its environment variables, and its registry row
in one merge request. If the retirement must move, update the row with the new date or condition
and the reason; silently overdue rows are a review finding.

## Procedures

### Add or change a flag

1. Classify it (FF-01). If it is configuration, stop: it does not belong here.
2. Create `docs/tech/feature-flags.md` from the template below if it does not exist.
3. Add or update the row with every required column (FF-03).
4. Add the per-environment values to `docs/deployments/next.md` under environment variables.

Done when the row is complete and the deployment note lists every environment that needs a value.

### Remove a flag

1. Search the whole repository (code, `.env*`, tests, CI, docs) for every name in the row.
2. Delete the reads and keep only the surviving behavior.
3. Delete the row.
4. Add a line to `docs/deployments/next.md` to delete the variable in each environment.

Done when a repository-wide search for each flag name returns no hit outside deployment notes and historical release notes.

### Audit the registry

1. List every flag the code reads (runtime and build-time environment variables, config files)
   and diff it against the registry. Report unregistered flags and stale rows.
2. List `release` rows whose retirement date has passed or whose condition looks met.

Done when every flag read by the code has exactly one row and every overdue row is reported.

## Template

```markdown
# Feature flags

Rules: [feature-flags-registry](https://gitlab.com/GregoireGiraud/ai-tooling/-/blob/main/plugins/documentation/skills/feature-flags-registry/SKILL.md)

## Release flags

| Flag | Purpose | Retirement | Added |
| ---- | ------- | ---------- | ----- |

## Ops flags

| Flag | Purpose | Added |
| ---- | ------- | ----- |
```
