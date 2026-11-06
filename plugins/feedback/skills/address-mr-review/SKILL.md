---
name: address-mr-review
description: "Analyze and address GitLab merge request feedback with explicit approval boundaries. Use when asked to review MR comments, propose responses, implement approved feedback, amend ticket commits, reply to discussions, or explicitly resolve discussions."
argument-hint: "Optional merge request and repository, plus requested actions such as address, amend, answer, or resolve"
user-invocable: true
disable-model-invocation: false
---

# Address MR Review

Orchestrate one GitLab merge request review round from analysis through verified replies. Use `get-mr-comments` for retrieval; this skill owns reasoning and mutations.

## Required capabilities

Before any GitLab lookup, require and load `git-workflow:glab`. Before changing code,
also require `git-workflow:amend-and-force-push`. If a required skill is missing, stop the
dependent operation before modifying code and give the current client's installation command:
`codex plugin add git-workflow@ai-tooling`, `copilot plugin install git-workflow@ai-tooling`,
or `claude plugin install git-workflow@ai-tooling`. Enable it and start a new session.
Local triage remains available through `feedback:feedback-chronicle` without Git Workflow.

## Target Resolution

1. Explicit merge request and repository input wins.
2. Without explicit input, use the current branch and its merge request.
3. Use another task from conversational context only when it is unambiguous.
4. If branch and conversational context identify different merge requests, ask which one to use.

## Analysis Phase

1. Read repository instructions, MR metadata and diff, relevant code, and focused tests.
2. Invoke `get-mr-comments` and retain its structured discussion and note IDs.
   Classify only `review_feedback` notes. Keep `agent_implementation_note` notes as context;
   a human reply to one makes that reply actionable, including when both share an author account.
3. Consult the configured issue tracker only when scope, acceptance criteria, or a disputed business decision requires it.
4. When a comment expresses a general coding rule, inspect the entire MR for similar occurrences.
5. Classify every `review_feedback` note or actionable discussion, using agent notes only as
   context, as one of:
   - `Needs decision`
   - `Disagree`
   - `Accept`
   - `Already addressed`
   - `Question`
   - `Out of scope`
   - `Informational`

The session-start MR summary can identify the likely MR and provide a bounded unresolved-thread
count, but it is never sufficient for review analysis. Always use `get-mr-comments` for the
complete human discussion state before classifying or addressing feedback. Capturing an item in
`feedback-inbox` does not promote it or change the classification below.

Show `Needs decision` and `Disagree` items first. Preserve MR order for the remainder. Keep every item individually visible, even when several share a theme.

Report every classified feedback item directly in the current session, using the proposal format below,
before waiting for approval. The inbox is future-session evidence and must never be the only place
where the assessment, proposed action, or proposed reply is shown. Routine inbox capture is
invisible to the user; report only a capture failure or an ambiguous store target.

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

## Feedback Knowledge Capture

Capture human feedback after analysis has established its classification, assessment, and proposed
action or reply. Do this before execution or a user decision so the triage decision cannot be
forgotten:

1. Invoke `feedback-inbox` with the exact human feedback and agent-note context, if present,
   plus the classification, assessment,
   proposed action, proposed reply, and any user decision already recorded. Do this silently;
   the current-session report remains the user-facing record of the analysis.
2. Let `feedback-inbox` persist the item as compact local evidence with its triage metadata. It
   does not promote a rule, change code, or mutate GitLab.
3. If the user declines the action, marks it out of scope, or chooses not to reply, update the
   same inbox entry with that outcome rather than deleting the evidence immediately.
4. After a reply or other GitLab action succeeds, update the same inbox entry with the final
   outcome, posted note ID, commit or head SHA when relevant, and whether the discussion remains
   unresolved.

Do not capture a raw unassessed review round from this workflow. Historical raw harvesting belongs
to `feedback-chronicle`, which may intentionally populate an `untriaged` inbox first.

## Execution Boundary

An analysis-only request finishes after assessments, proposals, and local capture.
A request to address feedback authorizes the actions below; an answer-only request changes no code.

After reporting every comment, automatically address clear and obvious accepted findings: make the
code change, run focused validation and formatting, amend the latest task-branch commit, force-push with
lease, and post the proposed replies. Do not wait for another confirmation for these points.

If a finding is uncertain, address only the clear points, then report the uncertain point and the
guidance needed from the user. Do not make speculative changes or claim an uncertain point is fixed.

An explicit user decision is still required for an unresolved `Needs decision` or `Disagree` item,
and resolution is never included implicitly. Resolving a discussion requires a separate explicit
instruction.

Resolution is never included implicitly. It requires a separate explicit instruction, given either in the original request or afterward. Never infer resolution permission from `address`, `answer`, `amend`, successful validation, or approval of proposed replies.

## Execution

1. Address clear accepted items and explicit user decisions; leave uncertain items unchanged.
2. Run focused behavioral checks and the repository-required formatter.
3. Run full QA only for broad or high-risk changes, or when explicitly requested.
4. Invoke `git-workflow:amend-and-force-push` to amend the latest commit of the task branch,
   including branches containing several commits, and handle the safe force-push. Supply the exact
   task paths and MR target. Preserve earlier commits and unrelated work; changing an older commit
   requires a separate request. Never create a generic review-fix commit.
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

- [ ] Every review feedback note classified; agent explanations used only as context
- [ ] Classified feedback persisted in `feedback-inbox`, or the capture was explicitly skipped
- [ ] Decision blockers and disagreements presented first
- [ ] Actions and replies authorized by the request; uncertain decisions explicitly settled
- [ ] Resolution separately authorized for each intended discussion
- [ ] Focused validation and formatting passed
- [ ] Code corrections amended into the latest task-branch commit when needed
- [ ] Force-push completed with lease
- [ ] Replies claiming a code correction posted only after successful validation and push
- [ ] Successful replies or actions updated the corresponding inbox entries with their outcomes
- [ ] Mutations verified by stable discussion ID
- [ ] Final report distinguishes replies from resolutions

## Example Prompts

- `/address-mr-review`
- `/address-mr-review 1269`
- `Analyze the current MR comments and propose exact actions and replies`
- `Address the approved feedback, amend, push, and answer without resolving`
- `Resolve only the discussions I explicitly approved for resolution`
