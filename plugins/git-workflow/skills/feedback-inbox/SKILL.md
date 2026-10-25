---
name: feedback-inbox
description: "Capture human GitLab merge request feedback in the configured feedback knowledge inbox without classifying or promoting it. Use when address-mr-review or feedback-chronicle has retrieved review discussions that must not be forgotten."
argument-hint: "Structured GitLab review discussions and the feedback knowledge store"
user-invocable: false
disable-model-invocation: false
---

# Feedback Inbox

Capture review evidence as a small, idempotent persistence step. This skill is deliberately
mechanical: it preserves feedback for later sessions and never decides that a comment is a rule.
It is an internal helper for its calling workflow and should be nearly invisible to the user.
For v0, the default store is the ignored `.git-workflow-feedback/` directory associated with the
target repository or workspace.

## When to Use

- `address-mr-review` has retrieved a new review round.
- `feedback-chronicle` has harvested discussions from the user's merge requests.
- Another workflow has structured human review feedback that must remain available for triage.
  Agent implementation notes may accompany a human reply as context, but are not feedback entries.

## Store Resolution

Use the discovery rules in `feedback-record/references/storage-format.md`:

- in a single repository, write to `<repo-root>/.git-workflow-feedback/`;
- in a multi-repository workspace, route each discussion to the store of its source repository;
- do not write review evidence to a workspace-root store unless the source repository cannot be
  identified and the user explicitly chooses that store.

If a required store is absent, create the small directory and its `inbox.md` only when the caller
has established that this local ignored store is intended. If the target store is ambiguous, use the
host's native question facility when available; otherwise ask one concise question.

## Responsibilities

- Append supplied human review items to the configured `inbox.md`, grouped beneath their MR.
- Preserve exact comment bodies and any replies that actually exist.
- Use the source URL as the displayed identity and deduplication key.
- Mark new entries as `untriaged` unless the caller supplies an already established triage status.
- Persist caller-supplied classification, assessment, proposed action or reply, and final outcome
  exactly; do not infer or revise those fields.
- Leave existing rules and `index.md` untouched.

## Non-Responsibilities

- Do not classify feedback.
- Do not decide whether feedback deserves a rule.
- Do not merge similar comments.
- Do not promote, reject, or delete an inbox item.
- Do not call GitLab to reply to, resolve, or modify a discussion.

## Procedure

1. Resolve the target repository store using the Store Resolution rules.
2. Read the existing `inbox.md` before writing.
3. Use the source URL as the source identity and deduplication key. For a threaded discussion, use
   the URL of the first human note; for a standalone note, use its note URL. Keep provider IDs,
   note IDs, head SHAs, and locations out of the compact entry unless recovery requires them.
4. Add one compact comment entry beneath the MR heading, retaining all supplied human notes in
   order. If the caller has already assessed the item, include that metadata without turning this
   mechanical capture step into classification. Keep the MR title and date on the group heading,
   and use a tiny comment recap as the entry heading.
5. Skip an entry that already has the same source URL. If its source content or replies changed,
   update the existing snapshot without creating a duplicate. Merge newly supplied triage or
   outcome metadata into that same entry.
6. Keep routine capture, update, and deduplication results internal to the calling workflow. Surface
   only a failure or an ambiguous store target.

Capture is local knowledge-store state, not approval to change code, rules, or GitLab.

## Required Evidence

Each entry should retain, when available:

- merge request title, IID, and date on the MR group heading
- a short comment recap
- status and scope
- the source URL
- complete human note bodies and any replies that actually exist

Use the storage conventions owned by `feedback-record` when the store format is unclear.

## Interactions

- `address-mr-review` supplies the current review discussions.
- `feedback-chronicle` supplies historical or incremental discussions.
- `feedback-record` later consumes a validated inbox entry.
