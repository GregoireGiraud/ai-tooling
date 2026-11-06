---
name: feedback-chronicle
description: "Harvest by default, triage, and learn from the user's GitLab merge request feedback across repositories. Use when chronicle scope is provided, when reviewing past feedback, or when processing the feedback inbox."
argument-hint: "Optional GitLab projects, merge requests, time range, or inbox triage scope"
user-invocable: true
disable-model-invocation: true
---

# Feedback Chronicle

Turn review history into explicit, user-validated engineering knowledge. The Chronicle owns the
intelligence and the lifecycle; it uses `feedback-inbox` for capture and `feedback-record` for
validated storage changes.

This is not a generic code review and it is not model training. It is a bounded workflow for
learning from feedback received on the user's own merge requests and from the user's own review
observations.

## Default Invocation Behavior

A bare or otherwise unspecified Chronicle request defaults to **Harvest**, not triage. Harvest only
after the user provides a bounded time range, project/MR scope, or equivalent limit. If the request
does not provide one, ask immediately through the host's native question facility:

> What date range or explicit project/MR scope should I harvest?

Do not silently choose all history, the current year, or an unbounded repository history. A request
such as the following is sufficiently bounded and should harvest directly:

```text
/feedback-chronicle Please chronicle all MRs authored by me from the last 2 months.
```

Use **Triage** only when the user explicitly asks to process the current inbox without harvesting,
or explicitly says not to harvest. Use **Reconcile** when the user requests harvesting followed by
triage. If the user gives a harvest scope but does not request triage, leave the captured entries
untriaged.

## Modes

Support the mode implied by the request:

- **Harvest**: fetch historical or new discussions and put them in `inbox.md`.
- **Triage**: analyze existing inbox entries and propose classifications, links, and rules.
- **Reconcile**: harvest first, then triage the resulting inbox entries.

Do not silently perform a broad historical harvest when the user only asks to triage the current
inbox.

## Knowledge Store

Resolve feedback stores using the discovery rules in
`feedback-record/references/storage-format.md`. For v0, the default store is the ignored
`.git-workflow-feedback/` directory in the target repository. If the session is opened at a
multi-repository workspace root, inspect both the workspace-root store and the store belonging to
the repository being worked on. Route evidence to the source repository's store.

When working inside a repository, do not inspect ancestor stores by default. Follow an ancestor only
when the local `index.md` contains an explicit relative Markdown link to that parent index or rule.
Use the host's native question facility when available when store scope, rule ownership, or a parent
link is ambiguous; otherwise ask one concise question. Never scan the home directory broadly.

The v0 store is intentionally small:

```text
<repo-root>/.git-workflow-feedback/
├── index.md
├── inbox.md
├── inbox-archives/
│   └── mr-0007-2026-09-06.md
└── rules/
    └── R-###-slug.md
```

Read each discovered `index.md` as a compact rule catalog. Read individual rule files only after a
rule is relevant to the current item or a decision is uncertain. Deduplicate linked rules by their
resolved store path and immutable rule ID.

`inbox-archives/` is a processed-MR ledger, not a second active inbox and not a month/year archive.
Create one file per processed MR that had at least one human comment. Use the format
`mr-<zero-padded-IID>-<mr-date>.md`, for example `mr-0007-2026-09-06.md`, and use the same MR date
shown in the MR heading. Do not create archive files for MRs with no human comments. Do not create
year or month subdirectories.

An archive file records the MR URL, harvest scope/date, human-comment count, each source discussion,
its terminal outcome, and any linked rule. Keep it compact: GitLab remains the source of truth for
the raw review history. Archive only after every captured item for that MR has a terminal outcome
such as `recorded`, `answered`, `skipped`, or `no-action`.

## Harvest dependencies

Before GitLab discovery, require and load `git-workflow:glab`. If unavailable, stop collection
before changing the inbox and report the current client's installation command:
`codex plugin add git-workflow@ai-tooling`, `copilot plugin install git-workflow@ai-tooling`,
or `claude plugin install git-workflow@ai-tooling`. Enable it and start a new session.
Triage of captured local evidence requires neither Git Workflow nor GitLab. If missing evidence
requires a remote read, check its dependency before that read and report what remains unverified.

## Harvest Procedure

1. Resolve the GitLab projects and merge requests. For a personal history request, list merge
   requests authored by the user and retain the requested state or time scope. Use `glab mr list`
   for discovery, with `--author=@me`, `--all`, explicit `--repo` when needed, and pagination until
   the requested range is exhausted.
2. Retrieve complete human discussion threads, including replies and stable source identifiers.
   For every selected MR, invoke `$feedback:get-mr-comments` with an explicit repository and
   the `all human comments` scope. This is important for Chronicle: resolved discussions and old
   replies are evidence too. Agent implementation notes are context when a person replies, not
   separate feedback evidence. Reuse that skill's parsing, stable IDs, chronology, and pagination
   conventions instead of duplicating `glab api`/`jq` extraction in Chronicle. The default
   unresolved-only mode is appropriate for addressing current work, not for historical learning.
3. Exclude system notes unless they are necessary to understand the thread state.
4. Pass the structured discussions to `feedback-inbox` before analyzing them.
5. Leave captured entries `untriaged` until the user or a later Chronicle pass triages them.
6. In a multi-repository workspace, keep each source repository's inbox separate and use the
   workspace-root store for shared rules and explicit links, not as a combined evidence dump.
7. After the selected MR's entries reach terminal outcomes, write its compact archive file under
   `inbox-archives/` if and only if the MR contained at least one human comment. Then use
   `feedback-record` to remove the processed inbox entries, leaving only deduplication tombstones.

GitLab remains the source of truth for raw review history. The knowledge store keeps pending inbox
evidence, compact processed-MR archive ledgers, and the links needed by validated rules.

## Triage Procedure

For every untriaged entry:

1. Read its full thread, including the user's response and the resulting decision when available.
2. When intent, scope, rule ownership, or the desired outcome is ambiguous, ask the user through
   the host's native question facility (the Codex equivalent of `askQuestion`) before classifying
   or recording a decision. Do not infer the answer from the comment.
3. Classify it as one of:
   - `one-off`
   - `preference`
   - `question`
   - `accepted-finding`
   - `existing-rule`
   - `candidate-rule`
   - `disagree`
   - `needs-decision`
4. Check the local compact index first, then the workspace-root index in a multi-repository
   session, then only the ancestor indexes explicitly linked by the local index.
5. Treat similarity as a proposal only. Do not merge feedback based on wording alone.
6. Count occurrences by distinct merge request, not by repeated notes in one thread or one review
   round.
7. For an existing rule, explain why it appears to match and propose an evidence addition.
8. For a new candidate, propose its title, scope, applicable conditions, summary, and rule text.
9. For a one-off, preference, disagreement, or unresolved conflict, propose no rule change.
10. When the user chooses not to record an item, persist an explicit `skipped` outcome and the
    user's exclusion decision before removing or tombstoning the evidence. A refusal to record is
    meaningful workflow state, not an absent decision.
11. Ask the user to arbitrate ambiguous scope, contradictory feedback, parent-rule ownership, and
    promotion decisions.

One isolated comment may justify a rule when its impact is high and its scope is precise. Repetition
is evidence, not an automatic threshold.

## GitLab Harvest Examples

These are example requests and the expected routing, not additional commands or a new CLI:

- `/feedback-chronicle harvest all GitLab MRs authored by me in the current repository; include open, closed, and merged MRs, and capture every human discussion and reply`

  Discover the authored MRs with `glab mr list --author=@me --all --output=json`, then call
  `$feedback:get-mr-comments` for each IID with `all human comments` before sending unseen
  discussions to `feedback-inbox`.

- `/feedback-chronicle harvest my MRs in repertorium and budgetorium since 2026-01-01; keep each repository's inbox separate`

  Resolve both projects explicitly, paginate the MR list, retrieve all human comments per MR, and
  route each item to the source repository store. Do not combine the raw evidence in the workspace
  inbox.

- `/feedback-chronicle reconcile the MRs I authored this year, then triage only the newly captured inbox entries`

  Harvest first, leave new entries `untriaged`, then show classifications and proposed
  `feedback-record` operations. Do not promote anything without the user's validation.

- `/feedback-chronicle triage the current inbox and explain whether each item is a one-off, an existing rule, or a candidate rule; do not write rules`

  Skip GitLab discovery, read the current inbox and compact indexes, and show the evidence and
  distinct-MR count without invoking a recording operation.

- `/feedback-chronicle`

  Ask for a bounded date range or explicit project/MR scope before harvesting.

For a manual smoke check of the provider boundary, the underlying discovery shape is:

```bash
glab mr list --repo group/project --author=@me --all --output=json --per-page=100 --page=1
```

The detailed comment retrieval still belongs to `$feedback:get-mr-comments` (for example,
`all human comments` on MR `!123`), not to a second Chronicle-specific parser. If a provider call
cannot retrieve a complete page or thread, report the bounded result and do not present the
harvest as complete.

## Promotion and Recording

Only after explicit user validation may the Chronicle call `feedback-record` with a precise
operation:

- create a validated rule from an inbox entry;
- add evidence to a named existing rule;
- discard a triaged inbox entry;
- update an already validated rule after a user-approved decision.
- create a shared rule in a parent/workspace store and add explicit links to consuming child indexes.

Do not remove an inbox entry before `feedback-record` has completed successfully. Never promote a
comment merely because a model considers it generally useful. A shared parent rule must be an
explicit user decision; the Chronicle may propose the consuming child indexes but must not infer
them silently.

## Miss Diagnosis

When an entry appears to match an active rule, report possible causes separately:

- the rule was not applicable to this scope;
- the rule was applicable but was not loaded by preflight;
- the rule was loaded but ambiguous or incomplete;
- the rule was consciously waived;
- the rule was followed but the reviewer identified a new case;
- the available evidence cannot distinguish these cases.

Do not claim to know why an agent failed when the workflow did not record which rule IDs were
considered.

## Output

Show, for each triaged item:

- source MR and discussion;
- classification;
- matched rule or proposed candidate;
- evidence and distinct-MR occurrence count;
- unresolved decision;
- exact operation that would be passed to `feedback-record` after approval.

For each processed harvested MR, also report its `inbox-archives/mr-<IID>-<date>.md` path. If the MR
had human comments but is not yet terminal, say that no archive has been written yet. If the MR had
no human comments, report that no archive was created by design.

Keep one-off items visible until they are explicitly discarded so the user can validate the cleanup.
