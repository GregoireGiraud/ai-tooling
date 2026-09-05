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

Resolve the current branch's merge request with `glab mr view --comments --output=json`. Use `glab mr view <mr> --repo <namespace/project>` when the user provides another repository.

## Default Command

Default to unresolved threaded human discussions and all standalone human notes. Keep every human note in a discussion in chronological order, including existing replies.

```bash
glab auth status
glab mr view <mr> --comments --output=json | jq '
  def human_notes:
    [.notes[]? | select(.system == false) | {
      note_id: (.id | tostring),
      author: .author.username,
      resolvable: (.resolvable // false),
      resolved: (.resolved // false),
      body
    }];
  def location:
    ([.notes[]?
      | select(.system == false)
      | {
          path: (.position.new_path // .position.old_path // null),
          line: (.position.new_line // .position.old_line // null)
        }
      | select(.path != null or .line != null)] | first)
    // {path: null, line: null};
  {
    unresolved_discussions: [
      .Discussions[]?
      | select(.individual_note == false)
      | select(any(.notes[]?;
          .system == false
          and (.resolvable // false)
          and ((.resolved // false) == false)))
      | (location) as $location
      | {
          discussion_id: (.id | tostring),
          path: $location.path,
          line: $location.line,
          notes: human_notes
        }
    ],
    non_threaded_notes: [
      .Discussions[]?
      | select(.individual_note == true)
      | . as $discussion
      | .notes[]?
      | select(.system == false)
      | {
          discussion_id: ($discussion.id | tostring),
          note_id: (.id | tostring),
          author: .author.username,
          body
        }
    ]
  }'
```

## Variants

### Resolved discussions

```bash
glab mr view <mr> --comments --output=json | jq '[
  .Discussions[]?
  | select(.individual_note == false)
  | select(any(.notes[]?;
      .system == false
      and (.resolvable // false)
      and (.resolved // false)))
  | {
      discussion_id: (.id | tostring),
      notes: [.notes[]? | select(.system == false) | {
        note_id: (.id | tostring),
        author: .author.username,
        resolvable: (.resolvable // false),
        resolved: (.resolved // false),
        body
      }]
    }
]'
```

### All human comments

```bash
glab mr view <mr> --comments --output=json | jq '[
  .Discussions[]?
  | {
      discussion_id: (.id | tostring),
      individual_note,
      notes: [.notes[]? | select(.system == false) | {
        note_id: (.id | tostring),
        author: .author.username,
        resolvable: (.resolvable // false),
        resolved: (.resolved // false),
        path: (.position.new_path // .position.old_path // null),
        line: (.position.new_line // .position.old_line // null),
        body
      }]
    }
  | select(.notes | length > 0)
]'
```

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
2. Run the default query unless the user explicitly requests resolved or all comments.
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
