---
name: amend-and-force-push
description: "Amend a pushed single-commit branch, rebase it onto its base when needed, and force-push with lease. Use when updating an existing MR after local changes or review."
argument-hint: "Optional file paths; defaults to relevant changes in the current repository"
---

# Amend and force-push

Invoking `$git-workflow:amend-and-force-push` on its own authorizes the complete workflow:
stage the relevant changes, amend the commit, perform any necessary rebase, and push with
lease. No additional wording or confirmation is required. Reuse the same authorization when
an enclosing workflow requests these operations. An explicit inspection-only or plan-only
request limits execution accordingly.

## 1. Identify the scope

Use the current repository and branch unless the request names another target. Resolve its
absolute `repo_dir`, upstream `remote`, pushed `branch`, and staged, unstaged, and untracked changes.
Select only the requested changes and preserve unrelated work, including its index state.
Ask only when inspection cannot resolve a material ambiguity about the target or changes.

This workflow requires a pushed branch with one branch-owned commit relative to its base.
Report an inapplicable state, such as detached HEAD, an unpublished branch, or multiple branch
commits, without rewriting history. Use `branch-commit-and-create-pr` for a first push.

## 2. Fetch and plan the update

Identify `base_ref` from the explicit request, MR target, or repository default, in that order.
Fetch the upstream remote and inspect local HEAD against its branch tip. Proceed when the tips
match or the session establishes their difference as an authorized local rewrite. Reconcile
unexpected remote changes before rewriting, or stop with a divergence report. Record the verified
remote tip as `remote_sha` for the push lease. Check whether the base is already an ancestor of HEAD:

```bash
git -C "$repo_dir" merge-base --is-ancestor "$base_ref" HEAD
```

Exit status 0 means no rebase is needed; 1 schedules a rebase after amendment. Other failures
must be investigated before changing history. Announce the selected files, base, and intended
operations, then continue without waiting for approval.

## 3. Validate and amend

Set aside unrelated checkout and index changes before formatting or validation; restore them
after push or when stopping safely. Apply the repository's required formatter and run relevant
checks on the state intended for amendment.
Stage only the selected files and amend without opening an editor:

```bash
git -C "$repo_dir" add -- path/to/file1 path/to/file2 && \
git -C "$repo_dir" commit --amend --no-edit --no-verify
```

`--no-verify` skips pre-commit hooks after validation; retain pre-push hooks. Preserve the commit
message with `--no-edit`, or supply `-m` or `-F` when the requested change needs a revised message.
If there are no relevant local changes, skip amendment without creating an empty commit.
Continue with a pending rebase; otherwise restore preserved work and finish without pushing.

## 4. Rebase when needed

If a rebase was scheduled, the invocation already authorizes it. Once the selected changes are
committed and the checkout is clean, run:

```bash
git -C "$repo_dir" rebase "$base_ref"
```

Resolve conflicts when the intended result is clear. Otherwise abort with
`git -C "$repo_dir" rebase --abort`, restore preserved work, and report the conflict.
After a successful rebase, rerun checks affected by the new base.

## 5. Push and verify

Push to the verified upstream remote and branch, using the SHA recorded before rewriting:

```bash
git -C "$repo_dir" push --force-with-lease="refs/heads/$branch:$remote_sha" \
  "$remote" "HEAD:refs/heads/$branch"
```

If the lease is rejected, fetch and inspect the remote changes before reconciling them; never
refresh the lease and retry blindly or use bare `--force`. For any failure, identify the failed
operation and restore preserved work when safe rather than claiming completion.

Verify that the remote branch points to local HEAD and restore preserved checkout and index
changes. Report the final commit, whether a rebase was needed, validation results, and the MR
URL when available.
