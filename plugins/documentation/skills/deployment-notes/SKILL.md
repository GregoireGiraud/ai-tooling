---
name: deployment-notes
description: "Write concise human deployment briefs in docs/deployments/ with the extra manual actions required in production. Use when a change may require operator configuration, infrastructure or data operations, or migration decisions; when preparing a release or hotfix; or when reviewing deployment impact."
---

# Deployment notes

A deployment note is a quick brief for the human deploying a version. Less is more: every line
must help that person perform a necessary action or make a required deployment decision.
The agent researches the deployment process so the human receives a short, reliable todo list.
Keep that research and validation evidence in the merge request, outside the operator brief.

Keep the user-facing changelog for the tag in its own artifact, following the repository's
convention. Write notes in the repository's language. Existing rule IDs (`REL-xx`) remain stable.

## Rules

### REL-01: Files

```text
docs/deployments/
├── _template.md   # empty sections, copied to start next.md
├── next.md        # living note for the upcoming release
└── x.y.z.md       # one file per released version, never edited after release
```

The repository's `_template.md` is the source of truth; preserve its customizations. Only when
it is missing, initialize it from the [default template](assets/template.md).

When migrating operational notes from `docs/releases/`, move the template, living note, and
unreleased version notes to `docs/deployments/`, then update their links. Keep deployed archives
at their existing paths and leave tag changelogs in their current location.

### REL-02: Establish the manual work first

Before writing, trace the relevant deployment procedure and its actual automation: deployment
scripts, CI jobs, container startup, and Make targets as applicable. Determine which operations
already happen automatically and which additional actions the operator must perform.

Add those actions to `docs/deployments/next.md` in the merge request that introduces them.
Examples include a variable to set or delete, a command to run or schedule, an infrastructure
change, or a data operation outside the normal deployment process. A migration belongs here
only when it requires manual intervention or an operator decision.

Target production unless the repository explicitly deploys to other environments. Local
development setup belongs in development documentation. A change with no extra manual work
leaves `next.md` untouched; an entirely empty note is a valid result.

### REL-03: Fixed sections

Keep the repository template's sections and order; the default has four sections. Translate
labels to the repository's language and leave sections with nothing to do empty. Before and
after refer to when the human performs the action relative to deployment.

Use one `- [ ]` checkbox per action, or one table row per environment-variable change, with an
imperative instruction, its target, and a link to the originating merge request or ticket.
Put commands or SQL directly below the action when needed. Link to the exact administration
page or configuration destination when that is more useful.

### REL-04: Keep only actionable content

Provide the exact command, SQL, variable value or value source, or destination needed to perform
the action. Include an explanation only when it changes what the human must do or decide.
For example, name the variable to set and link its value source rather than asking the operator
to "configure the API".

The agent verifies commands and assumptions against the sources. Routine health checks,
functional acceptance, implementation summaries, and descriptions of automatic migrations add
no manual deployment action. Keep them in their relevant development or operations documents.

During review, justify why each retained action is indispensable beyond the existing deployment
process. If removing a line changes nothing the operator must do or decide, remove it. Prefer
fixing an unnecessary step over adding further steps to compensate for it.

### REL-05: Released notes are frozen

When preparing a version, `next.md` becomes `x.y.z.md` and a fresh `next.md` starts from `_template.md`.
A hotfix writes its own `x.y.z.md` directly on the hotfix branch. Once a version is deployed,
its file is history: corrections go in the next note.

Preparing notes does not create a tag or deploy. Use a pending date until the release date is known.

## Procedures

### Contribute to the upcoming release

1. Establish the extra manual work from the diff and deployment automation (REL-02). If there is
   none, stop without editing `next.md`.
2. Initialize `_template.md` only if missing (REL-01), then create `next.md` from the repository
   template if it does not exist.
3. Add each required action to its section, with its command or destination and source link.
4. Review necessity and executability (REL-04), leaving unused sections empty.

Done when every required manual action is covered and every retained line changes what the
operator must do or decide. Zero added lines is valid.

### Prepare a release

1. Reconcile `next.md` with the code to ship and deployment automation; remove actions for
   reverted changes or work now automated.
2. Cross-check the feature flag and command registries for manual configuration or commands
   this release requires. Use `feature-flags-registry` and `commands-catalog` when applicable.
3. Rename `next.md` to `x.y.z.md`, setting the version and known or pending date in its title.
4. Recreate `next.md` from `_template.md`.

Done when the version note follows the repository template and contains only necessary manual
actions, and the fresh `next.md` follows the same template with no actions.

### Prepare a hotfix

1. On the hotfix branch, create `docs/deployments/x.y.z.md` from `_template.md`.
2. Establish and write the extra manual actions as for an upcoming release.

Done when the hotfix note follows the repository template and covers its required manual
actions, if any.
