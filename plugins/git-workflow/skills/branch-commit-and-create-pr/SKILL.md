---
name: branch-commit-and-create-pr
description: "Deliver completed changes as a branch, conventional commit, push, and GitLab merge request. Accept an optional ticket reference and reuse an existing MR."
argument-hint: "Optional ticket reference, task paths, and target branch"
---

# Branch, commit, and create PR

Deliver already implemented and validated changes through the Git policy of the target repository.
A request to execute this workflow authorizes its routine Git and MR operations. Inspection-only
or local-only requests limit delivery accordingly.

## 1. Resolve the delivery

Inspect the absolute repository directory, branch, remote, staged and unstaged changes, and
untracked task files. Identify the task paths and validation already performed. Preserve unrelated
checkout and index changes. Clarify only an unresolved target or file scope.

Use a supplied ticket reference when available. Normalize its commit reference to uppercase and
its branch name to lowercase. Without a ticket, derive a concise branch name from the change and
omit tracker lookups and comments. Resolve the target from the request or an existing MR,
otherwise the repository default.

## 2. Create or reuse the branch and commit

Use the current task branch when appropriate. Otherwise create the selected branch from the
intended base, or inspect and reuse its existing local or remote branch. Protect unrelated work
before switching branches. An existing MR for the task keeps its source branch.

Invoke `git-workflow:git-commit` with the selected paths and optional ticket reference.
If the task is already committed, continue with that commit instead of requiring a dirty checkout
or creating an empty commit. Report when neither relevant changes nor a task commit exist.
An existing MR receives a new commit by default; an explicit amendment request delegates to
`git-workflow:amend-and-force-push` instead.

## 3. Prepare the description and update the base

Use the installed `visual-pr` skill for the description, keeping this workflow responsible for
commit, push, and MR creation. If unavailable, write a brief reason, reviewer-relevant caveats,
a small change outline, and a ticket link when present. Report the missing optional skill.
Write the multiline description to a file.

Fetch the remote. For a published topic, verify its history against local HEAD and record the
remote tip as `remote_sha` before any rewrite. Reconcile unexpected remote changes before proceeding;
only the verified task history or a session-authorized local rewrite may replace that remote tip.
Inspect whether the detected base is an ancestor of HEAD. When it is not,
invoke `git-workflow:rebase` with the explicit base and **local-only** publication mode. Rerun
checks affected by the new base before publication. Initial behavioral validation belongs to the
implementation step; delivery adds validation only when its own changes require it.

## 4. Push and create the MR

Invoke `git-workflow:glab` for its repository-scoped scripts. Set `glab_skill_dir` to the absolute
directory containing that loaded skill's `SKILL.md`. Resolve scripts there, independently of the
working directory or installed cache layout.

For a first publication or fast-forward update, push with upstream tracking:

```bash
git -C "$repo_dir" push --set-upstream "$remote" "HEAD:refs/heads/$branch"
```

For a published branch rewritten by the authorized rebase or an established local rewrite,
use the tip recorded before rewriting as the lease:

```bash
git -C "$repo_dir" push --set-upstream \
  --force-with-lease="refs/heads/$branch:$remote_sha" "$remote" "HEAD:refs/heads/$branch"
```

If the lease is rejected, inspect remote changes instead of refreshing the lease and retrying
blindly. After a successful push, create or reuse the MR:

```bash
bash "$glab_skill_dir/scripts/mr-create.sh" \
  "$repo_dir" "$target_branch" "$mr_title" "$mr_description_file"
```

The script verifies that the pushed branch matches local HEAD and returns an existing open MR
instead of creating a duplicate. Its current GitLab project resolution uses `origin`; if the
selected publication remote differs, verify that both identify the same project before using it.
For an existing MR, refresh its description when the final scope changed and verify saved content.

Return the MR URL, commit, and relevant validation. Stop at delivery without monitoring CI.
On failure, identify the failed operation, preserve committed work, and report what remains.
Local-only delivery finishes before push and MR creation.
