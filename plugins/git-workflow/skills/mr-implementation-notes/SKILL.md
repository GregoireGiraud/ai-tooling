---
name: mr-implementation-notes
description: "Prepare concise agent implementation explanations as private GitLab MR draft notes, or list, publish, and discard those notes after human review. Use from implement after MR delivery or when the user asks to manage implementation notes on an existing MR."
---

# MR implementation notes

Explain noteworthy implementation choices at changed lines. Draft notes belong to the GitLab
account used by `glab` and remain private to that account until published. Work in the target
repository's language. The exact first-line marker stays in English so review workflows can
recognize these notes even when the agent and human use the same GitLab account.

## Target and format

Resolve an explicit repository and MR first; otherwise use the current branch's MR. Use the
`git-workflow:glab` skill for repository-scoped commands and check the authenticated account
before drafting so the completion report identifies who can see the private notes.

Start every note with exactly one of these lines:

```text
**[Agent implementation note]** · Decision
**[Agent implementation note]** · Constraint
**[Agent implementation note]** · Trade-off
```

Follow it with a blank line and a short explanation for a developer. `Decision` explains why
one approach was chosen. `Constraint` names an observed restriction in existing code or tools
and its effect. `Trade-off` states a chosen benefit and the actual cost accepted. Mention an
alternative only if it was genuinely considered. The note explains; it does not ask for a
change, approval, or review. A real unresolved problem belongs in the task report instead.

## Prepare private notes

Use decisions recorded during implementation, then inspect the final diff and available
investigation history. For a standalone retrospective invocation, include only motivations
supported by observable evidence. Skip obvious code, established conventions, decisions already
explained in the plan or issue, and rationales that cannot be reconstructed reliably. Zero notes
is a valid result.

After the MR exists, read its latest diff, existing draft notes, and published agent notes in
`review.json`. Avoid duplicate explanations when an MR is updated.
For each selected decision, choose a relevant changed line in the latest diff and create an
unpublished note with `glab mr note draft create <iid> --file <path> --line <line>`, passing the
body through standard input. If no suitable changed line exists, omit the note and report why.
Record each returned draft ID, category, path, line, and summary. Never publish in this mode.

## List, publish, or discard

Read current drafts with `glab mr note draft list <iid> --output json`. Show only notes whose
body starts with `**[Agent implementation note]**`, retaining their draft IDs, locations,
categories, and complete bodies. Keep the other pending review comments untouched.

Publish or delete only after the user explicitly names those actions. "Publish all" means all
marked agent implementation notes on this MR, not all drafts owned by the account. If the user
selects IDs, act only on those IDs; leave unspecified notes private. Check each ID against the
current draft list and marker before acting. Use
`scripts/manage-drafts.sh <repo-dir> <iid> <publish|delete> <draft-id>...` for targeted
operations. It validates all selected IDs before mutation, uses the individual GitLab API
endpoints, and verifies that they leave the pending list. Never call bulk draft publication.
Refresh relevant MR discussions after publication. Report the IDs and MR URL or exact failures.
Do not reissue a mutation when its first result is uncertain; inspect GitLab state first.

The marker identifies only that note. A human reply in the same published discussion is review
feedback and remains actionable through `get-mr-comments` and `address-mr-review`.
