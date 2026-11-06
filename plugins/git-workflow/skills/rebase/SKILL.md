---
name: rebase
description: "Rebase a topic branch onto its requested or detected base, resolve understood conflicts, and update its published branch with lease. Call from delivery workflows for a local rebase before their own push."
argument-hint: "Optional base branch; specify local-only when the caller owns the push"
---

# Rebase

An execution request authorizes the rebase and, for a published branch, its push with lease.
An inspection-only request stays read-only. A local-only request leaves publication to the caller.
`branch-commit-and-create-pr` and `amend-and-force-push` use this local-only mode.

## 1. Resolve the branch and base

Identify the absolute `repo_dir`, topic `branch`, upstream `remote`, and pre-existing checkout
and index changes. Require a branch distinct from its base and permitted by the repository's
history-rewrite policy. Preserve unrelated changes and their index state.

Choose the base from the explicit request, MR target, or repository default, in that order.
Resolve it to the fetched remote-tracking `base_ref`; a repository may use `main`, `develop`,
or another branch. Ask only when inspection leaves a material ambiguity.

## 2. Fetch and determine the required work

Fetch the selected remote. If the topic is published, record its remote tip as `remote_sha`.
Check local and remote history before a rewrite: retain authorized local commits or rewrites,
and reconcile unexpected remote changes before proceeding. A failed fetch leaves remote state
unknown and stops the update.

```bash
git -C "$repo_dir" merge-base --is-ancestor "$base_ref" HEAD
```

Exit status 0 means the base is already included; skip the rebase. Status 1 schedules a rebase.
Investigate any other status before changing history. Announce the base, publication mode,
and preservation needed, then continue without a routine confirmation.

## 3. Rebase and validate

Set aside checkout and index changes before rebasing. With a clean checkout, run:

```bash
git -C "$repo_dir" rebase "$base_ref"
```

For conflicts, inspect both changes and preserve their intended behavior. Stage understood
resolutions and continue with `GIT_EDITOR=true git -C "$repo_dir" rebase --continue` until done.
If intent is uncertain, abort the rebase, restore preserved work when safe, and report the
conflicted files and decision needed. Choosing a side is not a general resolution rule.

After a rebase, verify that `base_ref` is an ancestor of HEAD, inspect the resulting task diff,
and rerun checks affected by the new base. A successful command alone does not prove the
resulting behavior.

## 4. Publish when applicable

In local-only mode or on an unpublished branch, leave HEAD local. The caller owns the first
push and any MR creation. Otherwise push only when local HEAD differs from the verified remote
tip, including an already authorized local rewrite when no new rebase was needed:

```bash
git -C "$repo_dir" push --force-with-lease="refs/heads/$branch:$remote_sha" \
  "$remote" "HEAD:refs/heads/$branch"
```

A rejected lease requires inspection of the new remote state, not a blind retry with a fresh
lease. Verify the published SHA, restore preserved checkout and index changes, and report the
base, resulting commit, validation, and whether publication occurred. On failure, report the
completed operation and remaining blocker without claiming that the branch is synchronized.
