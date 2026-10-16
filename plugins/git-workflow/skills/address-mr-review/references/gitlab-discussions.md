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

Use the `glab` skill's scripts (`../glab/scripts/` from this skill's directory) with the absolute repository directory;
they never depend on the current directory.

Reply to one discussion, writing the approved reply to a file first:

```bash
../glab/scripts/mr-reply.sh "$repo_dir" "$mr_iid" "$discussion_id" "$reply_file"
```

Reply and resolve one explicitly authorized discussion:

```bash
../glab/scripts/mr-reply.sh "$repo_dir" "$mr_iid" "$discussion_id" "$reply_file" --resolve
```

The script refetches the discussion and prints `reply_present` and `resolved`; use that output
as the verification. To inspect a touched discussion again, run `mr-snapshot.sh --refresh` and
read it from `review.json`.

After each mutation, compare the returned discussion ID and state with the intended operation. Do not continue to the next discussion until verification succeeds.

## Mutation Ledger

Keep a ledger throughout execution:

```text
discussion_id | intended reply | reply posted | resolution authorized | resolved
```

Record final state from the verification response, not from the mutation command's exit status.
