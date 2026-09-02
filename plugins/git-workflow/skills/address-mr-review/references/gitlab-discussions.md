# GitLab Discussion Mutations

Use stable GitLab discussion IDs for replies, resolution, and verification. Never process discussions by array position because new activity can reorder the response.

## Safety Contract

- Preserve the discussion ID returned by `get-mr-comments`.
- Use a discussion ID, not a note ID, in discussion mutation endpoints.
- Post replies only after approved code changes pass validation and are pushed.
- Resolve only when the discussion is resolvable and resolution was explicitly authorized.
- Never resolve standalone `individual_note` discussions.
- Perform one mutation at a time and verify it before continuing.
- Refetch each touched discussion by ID before reporting success.

## API Mechanics

Run commands from the target repository so `glab` resolves `projects/:id` correctly. For another repository, use `glab -R <namespace/project>` where the command supports it or change to that repository first.

Reply to one discussion:

```bash
glab api \
  --method POST \
  "projects/:id/merge_requests/$mr_iid/discussions/$discussion_id/notes" \
  --raw-field body="$reply"
```

Resolve one explicitly authorized discussion:

```bash
glab api \
  --method PUT \
  "projects/:id/merge_requests/$mr_iid/discussions/$discussion_id" \
  --field resolved=true
```

Verify the exact touched discussion:

```bash
glab api \
  "projects/:id/merge_requests/$mr_iid/discussions/$discussion_id" |
jq '{
  id,
  individual_note,
  notes: [.notes[]? | select(.system == false) | {
    id,
    author: .author.username,
    resolvable: (.resolvable // false),
    resolved: (.resolved // false),
    body
  }]
}'
```

After each mutation, compare the returned discussion ID and state with the intended operation. Do not continue to the next discussion until verification succeeds.

## Mutation Ledger

Keep a ledger throughout execution:

```text
discussion_id | intended reply | reply posted | resolution authorized | resolved
```

Record final state from the verification response, not from the mutation command's exit status.
