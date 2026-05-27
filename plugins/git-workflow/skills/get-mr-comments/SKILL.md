---
name: get-mr-comments
description: 'List GitLab merge request comments with glab and jq. Use when you need PR review comments, unresolved discussions, inline file comments, or a compact summary of MR feedback from the CLI.'
argument-hint: 'Merge request number and optional scope, for example: 1269 unresolved review comments'
user-invocable: true
disable-model-invocation: false
---

# Get MR Comments

List merge request comments from GitLab with `glab mr view`, using `jq` to keep only the relevant discussion data.

## When to Use

- The user asks to list PR or MR comments.
- You need unresolved review comments before fixing review feedback.
- You need inline file comments with file path and line number.
- You need a compact summary of reviewer feedback inside a longer task.

## Default Command

Default to threaded human review comments only. Exclude system notes and standalone `individual_note` entries.

```bash
glab auth status
glab mr view <mr> --comments --output=json | jq '[
  .Discussions[]?
  | select(.individual_note == false)
  | .notes[]?
  | select(.system == false)
  | {
      id,
      author: .author.username,
      resolved: (.resolved // false),
      path: (.position.new_path // .position.old_path // null),
      line: (.position.new_line // .position.old_line // null),
      body
    }
]'
```

## Variants

### Unresolved only

```bash
glab mr view <mr> --comments --output=json | jq '[
  .Discussions[]?
  | select(.individual_note == false)
  | .notes[]?
  | select(.system == false)
  | select((.resolved // false) == false)
  | {
      id,
      author: .author.username,
      resolved: (.resolved // false),
      path: (.position.new_path // .position.old_path // null),
      line: (.position.new_line // .position.old_line // null),
      body
    }
]'
```

### Compact summary

```bash
glab mr view <mr> --comments --output=json | jq -r '[
  .Discussions[]?
  | select(.individual_note == false)
  | .notes[]?
  | select(.system == false)
  | {
      author: .author.username,
      resolved: (.resolved // false),
      path: (.position.new_path // .position.old_path // "general"),
      line: (.position.new_line // .position.old_line // "-"),
      body: (.body | gsub("\\n+"; " ") | gsub("  +"; " "))
    }
] | if length == 0 then
  "No threaded human review comments found."
else
  .[] | "- [resolved=\(.resolved)] \(.author) :: \(.path):\(.line) :: \(.body)"
end'
```

### All human comments

```bash
glab mr view <mr> --comments --output=json | jq '[
  .Discussions[]?
  | .notes[]?
  | select(.system == false)
  | {
      id,
      author: .author.username,
      resolvable: (.resolvable // false),
      resolved: (.resolved // false),
      path: (.position.new_path // .position.old_path // null),
      line: (.position.new_line // .position.old_line // null),
      body
    }
]'
```

## Procedure

1. Get the MR number.
2. Start with the default command.
3. Switch to `Unresolved only`, `Compact summary`, or `All human comments` only if the user asks for that scope.
4. Return the comments with path and line when available.

## Quality Checks

- Default mode excludes system notes and standalone notes.
- Keep `path` and `line` for inline comments when available.
- Keep full bodies in JSON mode. Normalize whitespace only in compact text mode.
- If nothing matches, say so explicitly.

## Example Prompts

- `/get-mr-comments 1269 unresolved review comments`
- `/get-mr-comments 1269 all review comments`
- `List the review comments on MR 1269`
- `Show unresolved PR comments for 1269 and summarize the themes`