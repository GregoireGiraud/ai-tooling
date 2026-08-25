---
name: branch-commit-and-create-pr
description: "Handle git workflow after code changes are ready: checkout a branch, stage files, create a conventional commit, push, and open a merge request. An optional issue or ticket reference may be included."
argument-hint: "Optional ticket id or feature name"
---

# Branch, Commit, and Create PR

Use this skill when code changes are complete and ready for a merge request, with or without an issue tracker reference.

## Workflow

1. Verify the worktree contains changes and identify the files in scope. If it is clean, stop without creating an empty commit.
2. Choose a lowercase ticket branch when a ticket exists (`PROJ-123` becomes `proj-123`); otherwise choose a concise kebab-case feature branch.
3. Check whether the branch already exists locally or on the remote and reuse it rather than creating a duplicate.
4. Present the complete remaining workflow as one chained command before executing it:

```bash
git checkout -b feature-name && \
git add path/to/file1 path/to/file2 && \
git commit -m "<type>(scope): <description>" && \
git push -u origin feature-name && \
glab mr create --fill --web
```

When a ticket exists, include `#PROJ-123` in the commit subject. Use the actual remote when `origin` is unavailable. Never force-push unless explicitly requested.

5. Execute the approved command as one chain. If it fails, report the exact failing step and leave existing branch or commit state intact.
6. After pushing, check whether the branch needs rebasing on `origin/develop`. If it does, ask whether to rebase before creating the merge request; otherwise create the merge request.
7. Do not attempt issue-tracker lookups or comments. Issue tracking integrations, if desired, must be configured separately by the user.

## Examples

- `Use branch-commit-and-create-pr for PROJ-123`
- `I finished the settings cleanup, now use branch-commit-and-create-pr`
- `Push my changes for feature-name`

## Related Skills

- **`rebase`**: Sync the current branch with the base branch and handle conflicts.
- **`amend-and-force-push`**: Amend an existing pushed commit and force-push it.
