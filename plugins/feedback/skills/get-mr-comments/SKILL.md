---
name: get-mr-comments
description: "Retrieve GitLab merge request discussions with stable IDs and exact bodies. Use when you need unresolved review threads, general MR feedback, standalone human notes, or structured input for an MR review workflow."
argument-hint: "Optional merge request and repository, plus resolved or all scope"
user-invocable: true
disable-model-invocation: false
---

# Get MR Comments

Retrieve merge request review state from GitLab without analyzing, answering, resolving, amending, or pushing anything. Preserve stable identifiers so another workflow can safely act on the result.

## Required capability

Before any GitLab lookup, require and load `git-workflow:glab`. If that skill is unavailable,
report how to install and enable `git-workflow@ai-tooling` through the current client and stop
the remote read. Give the current client's command: `codex plugin add git-workflow@ai-tooling`,
`copilot plugin install git-workflow@ai-tooling`, or `claude plugin install git-workflow@ai-tooling`.
Local evidence triage remains available through `feedback:feedback-chronicle`.
Set `glab_skill_dir` to the absolute directory containing the loaded glab skill's `SKILL.md`.
Use its scripts from that directory, not a relative path between installed plugins or a guessed
cache version. The glab skill owns CLI prerequisites and authentication guidance.

## Target Resolution

1. Explicit merge request and repository input wins.
2. Without explicit input, use the current branch and its merge request.
3. Use another task from conversational context only when it is unambiguous.
4. If branch and conversational context identify different merge requests, ask which one to use.

The session-start hook may provide the current MR number and, for a single repository, a bounded
count of unresolved human review threads. Treat that summary as a routing hint only: it is not a
complete comment listing and does not replace the detailed query below.

Resolve the target to an absolute repository directory and an MR IID. When the session-start
context does not give the current branch's IID, run
`glab mr list -R <repo-url> --source-branch <branch> --output json` once.

## Default Command

Run the `glab` skill's snapshot script, then read its `review.json` file:

```bash
bash "$glab_skill_dir/scripts/mr-snapshot.sh" "$repo_dir" "$mr_iid"
jq . <files.review path printed by the script>
```

`review.json` contains the lists below. Each discussion keeps its ID, file location, and every
non-system note in chronological order (`note_id`, `author`, `origin`, `resolvable`, `resolved`,
`body`). `origin` is `agent_implementation_note` only when the note starts with the exact
marker from `mr-implementation-notes`; other notes are `review_feedback`:

- `unresolved_discussions`: threads with review feedback and an unresolved resolvable note (default)
- `resolved_discussions`: resolvable threads whose notes are all resolved
- `resolved_agent_reply_discussions`: resolved agent-note threads with a human reply
- `non_threaded_notes`: standalone human notes with their `discussion_id` and `note_id`
- `all_feedback_discussions`: every discussion with at least one review feedback note
- `agent_implementation_notes`: agent explanations, including notes in mixed discussions

Default to `unresolved_discussions`, `resolved_agent_reply_discussions`, and
`non_threaded_notes`. Use other `resolved_discussions` only when the user asks for resolved
threads. For all human comments, use the cached
`all_feedback_discussions` list rather than calling the API again:

```bash
jq '.all_feedback_discussions' <files.review path>
```

Pass `--refresh` only when the user says comments changed but the MR's `updated_at` did not.
An agent-only discussion is context, not review feedback. When a person replies to an agent
note, keep the full discussion and surface the reply as feedback, even if both notes appear
under the same GitLab username. A reply left in a resolved agent-note discussion also appears
in the default list. It remains available for classification even if GitLab did not reopen it.

## Human Output

Render the structured result without truncating or rewriting bodies:

```text
MR !1234 - title
source-branch -> target-branch

Unresolved discussions: 1
Resolved agent-note discussions with replies: 1
Non-threaded notes: 1

1. Discussion abc123 - src/Foo.php:42
> Reviewer [review_feedback]:
> Original comment

> Author [review_feedback]:
> Existing response

2. Resolved agent-note discussion def456 - General
> Author [agent_implementation_note]:
> Original implementation explanation

> Reviewer [review_feedback]:
> General MR feedback

Non-threaded note ghi789
> Reviewer [review_feedback]:
> Standalone note
```

Always retain the structured JSON when another workflow will use the result.
Show `origin` beside each author in mixed discussions so a shared GitLab username does not
hide whether a note is an explanation or a review reply.

## Procedure

1. Resolve the repository and merge request using the target precedence.
2. Run `mr-snapshot.sh` once, then read the requested list from its cached files.
3. Return the requested scope in MR order: by default unresolved discussions, resolved agent-note
   discussions with human replies, and non-threaded notes, retaining the complete threads.
4. Include file and line when available; label missing locations as `General`.

## Quality Checks

- Default mode excludes system notes and agent-only discussions, but includes standalone human notes.
- Keep complete discussion chronology, discussion IDs, note IDs, path, and line.
- Preserve agent explanations as context in discussions containing a human reply.
- Keep bodies exact and untruncated.
- Never treat a standalone note as resolved merely because another comment appears to answer it.
- If nothing matches, say so explicitly.

## Example Prompts

- `/get-mr-comments 1269`
- `/get-mr-comments 1269 all review comments`
- `List the review comments on MR 1269`
- `Show resolved discussions for MR 1269`
