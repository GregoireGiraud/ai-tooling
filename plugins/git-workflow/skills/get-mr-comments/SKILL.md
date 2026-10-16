---
name: get-mr-comments
description: "Retrieve GitLab merge request discussions with stable IDs and exact bodies. Use when you need unresolved review threads, general MR feedback, standalone human notes, or structured input for an MR review workflow."
argument-hint: "Optional merge request and repository, plus resolved or all scope"
user-invocable: true
disable-model-invocation: false
---

# Get MR Comments

Retrieve merge request review state from GitLab without analyzing, answering, resolving, amending, or pushing anything. Preserve stable identifiers so another workflow can safely act on the result.

## When to Use

- The user asks to list PR or MR comments.
- You need unresolved review discussions before addressing feedback.
- You need inline or general feedback, including standalone notes.
- Another skill needs exact review content and stable GitLab identifiers.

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
../glab/scripts/mr-snapshot.sh <repo-dir> <mr-iid>
jq . <files.review path printed by the script>
```

`review.json` contains three lists, each discussion keeping its ID, file location, and every
human note in chronological order (`note_id`, `author`, `resolvable`, `resolved`, `body`):

- `unresolved_discussions`: threads with at least one unresolved resolvable human note (default)
- `resolved_discussions`: resolvable threads whose notes are all resolved
- `non_threaded_notes`: standalone human notes with their `discussion_id` and `note_id`

Default to `unresolved_discussions` plus `non_threaded_notes`. Use `resolved_discussions` only
when the user asks for resolved threads. For all human comments, filter the cached
`discussions.json` file instead of calling the API again:

```bash
jq '[.[] | {discussion_id: .id, individual_note,
  notes: [.notes[]? | select(.system == false) | {note_id: (.id | tostring), author: .author.username,
    resolvable: (.resolvable // false), resolved: (.resolved // false),
    path: (.position.new_path // .position.old_path // null),
    line: (.position.new_line // .position.old_line // null), body}]}
  | select(.notes | length > 0)]' <files.discussions path>
```

Pass `--refresh` only when the user says comments changed but the MR's `updated_at` did not.

## Human Output

Render the structured result without truncating or rewriting bodies:

```text
MR !1234 - title
source-branch -> target-branch

Unresolved discussions: 2
Non-threaded notes: 1

1. Discussion abc123 - src/Foo.php:42
> Reviewer:
> Original comment

> Author:
> Existing response

2. Discussion def456 - General
> Reviewer:
> General MR feedback

Non-threaded note ghi789
> Reviewer:
> Standalone note
```

Always retain the structured JSON when another workflow will use the result.

## Procedure

1. Resolve the repository and merge request using the target precedence.
2. Run `mr-snapshot.sh` once, then read the requested list from its cached files.
3. Return unresolved discussions in MR order, followed by non-threaded notes.
4. Include file and line when available; label missing locations as `General`.

## Quality Checks

- Default mode excludes system notes but includes standalone human notes.
- Keep complete discussion chronology, discussion IDs, note IDs, path, and line.
- Keep bodies exact and untruncated.
- Never treat a standalone note as resolved merely because another comment appears to answer it.
- If nothing matches, say so explicitly.

## Example Prompts

- `/get-mr-comments 1269`
- `/get-mr-comments 1269 all review comments`
- `List the review comments on MR 1269`
- `Show resolved discussions for MR 1269`
