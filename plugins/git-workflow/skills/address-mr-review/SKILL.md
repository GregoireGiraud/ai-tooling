---
name: address-mr-review
description: "Analyze and address GitLab merge request feedback with explicit approval boundaries. Use when asked to review MR comments, propose responses, implement approved feedback, amend ticket commits, reply to discussions, or explicitly resolve discussions."
argument-hint: "Optional merge request and repository, plus requested actions such as address, amend, answer, or resolve"
user-invocable: true
disable-model-invocation: false
---

# Address MR Review

Orchestrate one GitLab merge request review round from analysis through verified replies. Use `get-mr-comments` for retrieval; this skill owns reasoning and mutations.

## Target Resolution

1. Explicit merge request and repository input wins.
2. Without explicit input, use the current branch and its merge request.
3. Use another task from conversational context only when it is unambiguous.
4. If branch and conversational context identify different merge requests, ask which one to use.

## Analysis Phase

1. Read repository instructions, MR metadata and diff, relevant code, and focused tests.
2. Invoke `get-mr-comments` and retain its structured discussion and note IDs.
3. Consult the configured issue tracker only when scope, acceptance criteria, or a disputed business decision requires it.
4. When a comment expresses a general coding rule, inspect the entire MR for similar occurrences.
5. Classify every discussion and standalone note as one of:
   - `Needs decision`
   - `Disagree`
   - `Accept`
   - `Already addressed`
   - `Question`
   - `Out of scope`
   - `Informational`

The session-start MR summary can identify the likely MR and provide a bounded unresolved-thread
count, but it is never sufficient for review analysis. Always use `get-mr-comments` for the
complete human discussion state before classifying or addressing feedback.

Show `Needs decision` and `Disagree` items first. Preserve MR order for the remainder. Keep every item individually visible, even when several share a theme.

## Proposal Format

```text
1. Needs decision - src/Foo.php:42 - Reviewer

> Exact full comment

Assessment:
Why the choice is uncertain.

Question:
One concrete decision for the user.

Proposed action:
Exact code change, or "No code change."

Proposed reply:
> Exact reply that will be posted
```

## Approval Boundary

One explicit approval authorizes only the proposed:

- code changes
- focused validation and formatting
- amendment of the ticket-owned commit and force-push with lease
- MR replies

Resolution is never included implicitly. It requires a separate explicit instruction, given either in the original request or afterward. Never infer resolution permission from `address`, `answer`, `amend`, successful validation, or approval of proposed replies.

## Execution

1. Address only approved items.
2. Run focused behavioral checks and the repository-required formatter.
3. Run full QA only for broad or high-risk changes, or when explicitly requested.
4. Invoke `amend-and-force-push` to amend changes into the commit owned by the relevant ticket and handle the safe force-push. Never create a generic review-fix commit.
5. Do not poll CI unless explicitly requested.
6. Post replies only after validation and push succeed.
7. Match each comment's language and reply to every actionable item, including comments authored by the user.
8. Explain the outcome, rationale, and useful validation evidence in each reply.
9. Allow answer-only rounds without an amendment.
10. If validation or push fails, do not post a reply claiming the issue is fixed.

Before any GitLab mutation, read [GitLab discussions](references/gitlab-discussions.md) for the exact `glab` commands and verification procedure.

## Completion Report

```text
MR !1234

Code:
- 4 approved items addressed
- 1 answer-only item
- 0 out-of-scope changes

Git:
- Ticket commit amended: abc123 -> def456
- Force-pushed with lease

Validation:
- Focused tests passed
- Formatter passed
- CI not checked

GitLab:
- 5 replies posted
- 0 discussions resolved
- 5 remain unresolved intentionally
- Final state verified from GitLab
```

## Completion Checklist

- [ ] Every human discussion and standalone note classified
- [ ] Decision blockers and disagreements presented first
- [ ] Exact actions and replies explicitly approved
- [ ] Resolution separately authorized for each intended discussion
- [ ] Focused validation and formatting passed
- [ ] Changes amended into the correct ticket commit
- [ ] Force-push completed with lease
- [ ] Replies posted only after successful validation and push
- [ ] Mutations verified by stable discussion ID
- [ ] Final report distinguishes replies from resolutions

## Example Prompts

- `/address-mr-review`
- `/address-mr-review 1269`
- `Analyze the current MR comments and propose exact actions and replies`
- `Address the approved feedback, amend, push, and answer without resolving`
- `Resolve only the discussions I explicitly approved for resolution`
