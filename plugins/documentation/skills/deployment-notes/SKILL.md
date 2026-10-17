---
name: deployment-notes
description: "Write deployment instructions in docs/deployments/ (living next.md, one file per version). Use when a change requires configuration, infrastructure or data operations, risky migrations, deployment checks, or rollback steps; when preparing a release or hotfix; or when reviewing deployment impact."
---

# Deployment notes

A deployment note tells the operator what to do for a version to work: configuration to set,
operations to run, checks to perform, and how to recover. The author adds these instructions in
the merge request that creates the deployment need.

Keep the user-facing changelog for the tag in its own artifact, following the repository's
convention. Deployment instructions describe operator actions, not feature lists or comparisons
of application behavior before and after the code change.

Existing rule IDs (`REL-xx`) remain stable so review citations survive the skill rename.

## Rules

### REL-01: Files

```text
docs/deployments/
├── _template.md   # empty sections, copied to start next.md
├── next.md        # living note for the upcoming release
└── x.y.z.md       # one file per released version, never edited after release
```

When migrating from operational notes in `docs/releases/`, move the template, living note, and
unreleased version notes to `docs/deployments/`, then update their links. Keep deployed archives
at their existing paths and leave tag changelogs in their current location.

### REL-02: Write it in the merge request that causes it

A merge request that changes deployment needs adds its lines to `docs/deployments/next.md` in the same
diff. Deployment needs include: a new, changed, or deleted environment variable (feature flag
values included); a command to run, schedule, or unschedule; a data or infrastructure step outside
the application; a migration that is slow, locking, data-destructive, or irreversible; anything
that changes how to roll back.

A merge request with none of these leaves `next.md` untouched.

### REL-03: Fixed sections

Every deployment note has the five sections of the template, in order. A section with nothing to do
contains `None.`, so readers know it was considered rather than forgotten. Each line names the
environments it applies to and links the merge request or ticket that introduced it.

Before and after refer to when an operator performs the steps relative to deployment.

### REL-04: Steps are executable

Each manual step is written so someone who did not write the change can perform it: exact command,
exact variable name and value or value source, target environments, and how to verify success.
"Configure the API" is not a step; `GEOCODING_API_KEY` set in prod from the provider dashboard is.

Keep only instructions needed for this version beyond the existing deployment procedure.
Link that procedure instead of copying it. Include defaults or implementation details only when
they help the operator choose a value, run a step, or assess success. Omit benchmark results,
test counts, feature summaries, and details requiring no deployment action.

### REL-05: Released notes are frozen

When preparing a version, `next.md` becomes `x.y.z.md` and a fresh `next.md` starts from `_template.md`.
A hotfix writes its own `x.y.z.md` directly on the hotfix branch. Once a version is deployed,
its file is history: corrections go in the next note.

Preparing notes does not create a tag or deploy. Use a pending date until the release date is known.

## Procedures

### Contribute to the upcoming release

1. Check whether the change has deployment needs (REL-02). If not, stop.
2. Create `docs/deployments/_template.md` and `next.md` from the template below if they do not exist.
3. Add each need to its section with environments and a link (REL-03, REL-04).
4. Replace `None.` in any section you add a line to.

Done when every deployment need of the diff has an executable line in `next.md`.

### Prepare a release

1. Read `next.md` and check every line against the code to ship: variables still read, commands
   still present, steps still needed. Remove lines for reverted changes.
2. Cross-check the registries: every flag added or removed in this release has its environment
   line (see `feature-flags-registry`), every command to run or schedule has its step
   (see `commands-catalog`).
3. Rename `next.md` to `x.y.z.md`, set the version and known or pending date in its title.
4. Recreate `next.md` from `_template.md`.

Done when `x.y.z.md` has five sections, each with executable lines or `None.`, and `next.md` is empty.

### Prepare a hotfix

1. On the hotfix branch, create `docs/deployments/x.y.z.md` from `_template.md`.
2. Fill it with the hotfix's deployment needs, as for a release.

Done when the hotfix note exists on the hotfix branch and is complete.

## Template

```markdown
# Deploy x.y.z (YYYY-MM-DD or pending)

Rules: [deployment-notes](https://gitlab.com/GregoireGiraud/ai-tooling/-/blob/main/plugins/documentation/skills/deployment-notes/SKILL.md)

## Environment variables

None.

<!-- | Name | Action (add/change/delete) | Environments | Value or source | Link | -->

## Before deployment

None.

## After deployment

None.

## Migrations worth knowing

None.

## Rollback

None.
```
