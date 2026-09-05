---
name: feedback-record
description: "Apply an explicit, user-validated feedback knowledge-store operation: create a rule, attach evidence to an existing rule, update the index, and remove the recorded inbox entry. Use only after feedback-chronicle has made the decision."
argument-hint: "An explicit validated rule or evidence operation and the feedback knowledge store"
user-invocable: true
disable-model-invocation: false
---

# Feedback Record

Apply validated feedback knowledge changes without doing the analysis that led to them. This skill
is the storage boundary for the feedback workflow.

Before any write, read [Storage Format](references/storage-format.md). The reference owns the
file layout, metadata, IDs, statuses, scopes, source references, and index conventions so this
skill stays focused on the write contract.

## Preconditions

- The target store is explicit or resolved with the store-discovery rules in the reference.
- The requested operation was explicitly validated by the user.
- A new rule has a title, scope, applicable conditions, summary, and source evidence.
- Evidence additions identify an existing rule by immutable ID.
- Inbox removal identifies the exact source entry.
- If a rule is stored in a parent/workspace store, the consuming child indexes and relative links are
  explicitly identified.

If any decision is missing, stop and return the missing decision. Do not infer it from the comment.

## Supported Operations

### Create a rule

- Allocate the next unused three-digit rule number.
- Create `rules/R-###-slug.md`.
- Add the rule to `index.md` with the ID as a relative Markdown link.
- Link the source inbox entry and its GitLab evidence.

### Add evidence

- Locate the named rule by immutable ID.
- Add the new distinct-MR evidence without duplicating its source identity.
- Update the rule's occurrence details when the format requires it.

### Discard or complete an inbox entry

- Remove only the exact entry that was explicitly triaged.
- For a discarded item, keep only the compact processed-source tombstone required by the storage
  format; do not retain its comment body.

### Update a rule

- Apply only the requested title, scope, status, summary, or body change.
- Preserve the immutable rule ID and existing evidence unless the user explicitly changes them.

### Link a shared rule

- Keep the rule body in its selected parent/workspace store.
- Add a relative Markdown link to the rule in each explicitly selected child `index.md`.
- Do not copy the rule body into the child store.
- Verify that each link resolves from the child index.

## Write Order

1. Read and validate the current index, inbox, and target rule.
2. Write the rule change or new rule.
3. Update the index and verify the Markdown link.
4. Verify the resulting rule and source evidence.
5. Remove the inbox entry only after the validated rule/evidence is present.

If a step fails, leave the inbox entry in place and report the partial state. Do not modify GitLab,
application code, commits, or branches.

## Non-Responsibilities

- Do not classify comments.
- Do not decide whether a candidate deserves promotion.
- Do not search for similar rules.
- Do not fetch GitLab history.
- Do not create lint rules, tests, tasks, or CI gates.
- Do not commit or push the knowledge store automatically.
