---
name: merge-ready-prs
description: "Merge open GitLab merge requests or PRs that are actually ready: CI green, mergeable, rebased, and free of unresolved review threads. Use when: you want to keep the project healthy, avoid stacking PRs, prioritize the currently checked out branch, ask which clean MR to merge first when several are ready, then rebase and re-evaluate the remaining ones."
argument-hint: "Optional target branch or merge preference"
---

# Merge Ready PRs

Use this skill to merge one or more GitLab merge requests without letting stale or stacked branches accumulate.

This workflow should lean on the existing `glab` skill for GitLab operations and the existing `rebase` skill whenever another open branch needs to be refreshed on top of its target branch before it can be merged safely.

The goal is not to merge everything blindly. The goal is to keep the repository clean:
- merge only genuinely ready merge requests
- prefer the merge request for the currently checked out local branch
- ask the user to choose when several ready candidates exist
- after each merge, rebase and re-check the remaining candidates instead of merging a stale stack

## CLI Command Map

Use these commands explicitly rather than vague "check MR status" wording.

Safe read-only commands that are strong auto-approve candidates:

```bash
git rev-parse --abbrev-ref HEAD
git status --porcelain
git remote -v
glab auth status
glab mr list --not-draft --output=json --per-page 100 | jq '[.[] | {iid, title, state, detailed_merge_status, source_branch, target_branch, detailed_merge_status, has_conflicts, created_at, blocking_discussions_resolved, author: .author.username}]'
glab mr view <iid>
glab mr view <iid> -F json
glab mr view <iid> --unresolved
```

State-changing commands that should usually remain approval-gated:

```bash
glab mr merge <iid> --sha <sha> -y
glab mr merge <iid> --sha <sha> -d -y
glab mr merge <iid> --sha <sha> -s -y
git fetch origin <source_branch>:<source_branch>
git checkout <source_branch>
git fetch origin
git rebase origin/<target_branch>
git push --force-with-lease
git branch -d <branch>
git push origin --delete <branch>
```

Practical auto-approve recommendation:
- auto-approve the read-only `git` inspection commands above
- auto-approve `glab mr list` and `glab mr view` read commands (`glab mr view <iid>`, `glab mr view <iid> -F json`, `glab mr view <iid> --unresolved`)
- keep `glab api` reads optional for strict validation only
- keep merge, checkout, rebase, push, and delete commands manual

Optional strict-mode reads (not required in normal flow):

```bash
glab api "projects/:id/merge_requests/<iid>/pipelines"
glab api "projects/:id/merge_requests/<iid>/approvals"
glab api "projects/:id/merge_requests/<iid>/discussions?per_page=100"
glab api "projects/:id/merge_requests/<iid>/commits"
```

## Outcomes

By the end of this workflow, the agent should have:
- identified all open merge requests in the current GitLab repository
- classified each merge request as ready or blocked, with explicit reasons
- prioritized the merge request tied to the current local branch
- used the ask-questions tool if multiple ready candidates exist
- merged the selected ready merge request with `glab`
- rebased the next remaining candidate onto its target branch using the `rebase` skill
- re-validated CI, mergeability, approvals, and unresolved review threads after the rebase
- merged the next candidate only if it becomes clean again

## When to Use

- The repository has several open merge requests or PRs and you want to merge the clean ones first
- CI already passed for at least one open merge request
- You want to avoid leaving long-lived stacked branches in place after merging one branch
- You want the agent to use GitLab CLI instead of a browser-first workflow
- You want the currently checked out branch to be considered first, but not merged blindly if another clean MR should go first

## Readiness Criteria

Treat a merge request as ready only if all of the following are true:
- it is `opened`
- it is not draft and not work in progress
- the current user can merge it
- its latest merge-request pipeline is present and has status `success`
- it has no conflicts
- its merge status is clean after a fresh single-MR API read
- all blocking discussions are resolved
- there are no unresolved resolvable review notes in the discussions API
- approval rules are satisfied if the project uses them

Use these concrete checks:

### Merge Request Metadata

Fetch the open list first:

```bash
glab mr list --not-draft --output=json --per-page 100
```

Then refresh each candidate before deciding:

```bash
glab mr view <iid> -F json
```

Required fields and acceptable values:
- `state == "opened"`
- `draft == false`
- `work_in_progress == false` when present
- `has_conflicts == false`
- `user.can_merge == true`
- `head_pipeline.status == "success"` or `pipeline.status == "success"`
- `detailed_merge_status` should be `mergeable`, or `merge_status` should be `can_be_merged`

If the refreshed MR still reports `checking`, `unchecked`, or `need_rebase`, do not merge it yet.

### Review Threads and Discussions

Use both the fast gate and the precise gate:

```bash
glab mr view <iid> --unresolved
```

Block the merge if either condition is true:
- `blocking_discussions_resolved != true`
- any discussion note is `resolvable == true` and not resolved

Do not treat plain system notes or non-resolvable notes as blockers.

### Approvals

Default check (from MR view summary):

```bash
glab mr view <iid>
```

If the project uses approval rules and you need strict validation, verify them explicitly:

```bash
glab api "projects/:id/merge_requests/<iid>/approvals"
```

Approval gate:
- if `has_approval_rules == false`, there is no approval blocker
- otherwise require `approvals_left == 0` or `approved == true`

### Pipelines

Default check (from MR view summary):

```bash
glab mr view <iid>
```

Use the dedicated pipelines endpoint only when strict validation is needed or MR metadata is incomplete:

```bash
glab api "projects/:id/merge_requests/<iid>/pipelines"
```

Pipeline gate:
- at least one recent MR pipeline must exist
- the latest relevant pipeline status must be `success`
- treat `failed`, `canceled`, `running`, `pending`, or missing pipeline data as not ready

## Inputs

Optional inputs:
- a preferred target branch, if the repository uses something other than the MR target branch
- a merge preference such as deleting source branches after merge

Default behavior:
- operate on the current repository
- prioritize the currently checked out local branch if it has an open MR and is ready
- if several ready candidates remain, ask the user which one to merge first and mark the current branch as the recommended option
- default to a normal merge, not squash
- never use squash when the MR contains a single well named commit
- ask the user before squashing only if the commit history or commit subjects look messy

## Clarify First If Needed

Ask the user before merging only when one of these points is ambiguous:
1. whether source branches should be deleted after merge
2. whether a non-green pipeline should ever be tolerated for a specific branch
3. whether a messy commit history should be squashed before merge

Do not ask for confirmation if there is only one clearly ready candidate and the workflow requirements are already satisfied.

## Workflow

### 1. Load the Right Skills

Use the `glab` skill for GitLab operations.

If a remaining candidate needs to be refreshed on top of its target branch, invoke the `rebase` skill rather than improvising an alternate rebase flow.

### 2. Verify Local Git State

Before switching branches or rebasing anything:

```bash
git rev-parse --abbrev-ref HEAD
git status --porcelain
```

Rules:
- if `HEAD` is detached, stop and ask the user to check out a branch first
- if the working tree is dirty, stop before switching branches or rebasing another MR
- never discard or stash user changes automatically

### 3. Detect the Current Branch and Repository Context

Capture the local branch and confirm GitLab access:

```bash
git rev-parse --abbrev-ref HEAD
glab auth status
git remote -v
```

Use the current branch name as the default ranking signal, not as a blind merge instruction.

### 4. Enumerate Open Merge Requests

List all open non-draft merge requests in the current repository:

```bash
glab mr list --not-draft --output=json --per-page 100
```

For each candidate MR, fetch:
- MR summary from `glab mr view <iid>`
- structured MR metadata from `glab mr view <iid> -F json`
- unresolved-thread gate from `glab mr view <iid> --unresolved`
- optional strict checks with API endpoints for pipelines, approvals, discussions, and commits when required

Parallelize these read-only checks when practical.

### 5. Classify Candidates as Ready or Blocked

For every open MR, build a readiness summary.

Examples of blocked reasons:
- pipeline failed or still running
- no MR pipeline found from `projects/:id/merge_requests/<iid>/pipelines`
- `detailed_merge_status == "need_rebase"`
- `detailed_merge_status == "unchecked"` or `"checking"`
- `has_conflicts == true`
- unresolved review threads exist
- approval rules are still pending
- current user cannot merge

If no merge requests are ready:
- report the blocked candidates and the exact blockers
- stop without merging anything

### 6. Rank Ready Candidates

Sort ready candidates in this order:
1. the MR whose `source_branch` matches the current local branch
2. other ready MRs targeting the same default branch
3. remaining ready MRs in a stable order such as oldest created first

If exactly one ready candidate exists, proceed with it.

If multiple ready candidates exist, use the ask-questions tool to let the user choose the first merge. The question should include:
- MR number
- title
- source branch
- target branch
- pipeline status
- whether it matches the current local branch

Mark the current branch candidate as the recommended option when applicable.

### 7. Choose the Merge Method

Inspect the commit list before merging:

```bash
glab mr view <iid> -F json
```

If commit-level detail is required, use strict-mode API fallback:

```bash
glab api "projects/:id/merge_requests/<iid>/commits"
```

Rules:
- if the MR contains a single well named commit, never squash it
- if the MR contains several clean, meaningful commits, use a normal merge by default
- if commit subjects are noisy or low quality, such as `wip`, `fixup`, `tmp`, or otherwise unclear, ask the user whether to squash before merging

If the history is messy, use the ask-questions tool and present:
- normal merge
- squash merge

Default recommendation:
- normal merge

### 8. Merge the Selected MR Safely

Before merging, refresh the selected MR one more time and capture its latest SHA:

```bash
glab mr view <iid> -F json
```

Merge with SHA protection so only the reviewed commit is merged:

```bash
glab mr merge <iid> --sha <sha> -y
```

Preferred variant when the branch should be cleaned up immediately:

```bash
glab mr merge <iid> --sha <sha> -d -y
```

If the user explicitly chose squash because the history is messy:

```bash
glab mr merge <iid> --sha <sha> -s -y
```

Do not merge if the refreshed MR lost readiness between selection and merge.

### 9. Re-fetch Remaining Open MRs

After the first merge completes:
- fetch the open MR list again
- discard the merged MR from the candidate set
- re-evaluate remaining MRs from fresh API data

If the source branch should be cleaned up after merge, use explicit delete commands only after the MR is confirmed merged:

```bash
git branch -d <branch>
git push origin --delete <branch>
```

Do not keep using a stale pre-merge list.

### 10. Rebase the Next Candidate Before Considering Another Merge

For the next most relevant remaining candidate:
- check out its source branch locally if it exists
- if it does not exist locally, fetch it from origin and create a tracking branch
- invoke the `rebase` skill onto `origin/<target_branch>`

Suggested branch preparation:

```bash
git fetch origin <source_branch>:<source_branch>
git checkout <source_branch>
```

Then use the `rebase` skill with the MR target branch, typically:

```text
Use rebase to sync my branch with origin/<target_branch>
```

If the rebase fails or conflicts cannot be resolved automatically:
- stop and hand control back to the user
- report exactly which branch is blocked
- do not attempt to merge the blocked MR

### 11. Re-validate After Rebase

After rebase and push, do not merge immediately.

Re-check:
- single-MR metadata
- pipeline status
- unresolved discussions
- approvals

If the rebased MR is still running CI, wait for the pipeline outcome or use GitLab pipeline commands to monitor it. Only merge when the status returns to `success`.

If the rebased MR becomes ready and it is the only ready candidate, merge it.

If several remaining candidates are ready after the rebase, ask the user again which one to merge next.

### 12. Stop Conditions

Stop immediately and report the blocker if any of these occur:
- dirty working tree prevents safe checkout or rebase
- GitLab authentication fails
- no ready merge requests exist
- selected MR loses green CI or mergeability before merge
- unresolved review threads remain
- approvals are missing where required
- rebase cannot be completed automatically

## Decision Points

### Several Clean MRs Exist

- use the ask-questions tool
- present only ready candidates
- recommend the current local branch when it is one of the ready options

### Current Branch Has an Open MR but Is Not Ready

- explain why it is blocked
- do not privilege it over another truly ready MR

### The Next MR Needs Rebase

- invoke the `rebase` skill onto its target branch
- re-check CI and review state after the push
- merge only if it becomes ready again

### Pipeline Is Missing or Still Running

- treat the MR as not ready
- do not merge on optimism

### Old Stale MRs Are Open

- list them with blockers such as `need_rebase`, failed CI, conflicts, or unresolved comments
- leave them unmerged

## Completion Checklist

- [ ] Current branch detected
- [ ] Working tree safe for branch switching and rebase
- [ ] Open MRs listed from GitLab
- [ ] Each candidate refreshed from the single-MR API
- [ ] CI status checked from MR pipeline data
- [ ] Unresolved discussions checked from discussions data
- [ ] Approval status checked when approval rules exist
- [ ] Ready candidates ranked with current branch prioritized
- [ ] User asked to choose if multiple ready candidates exist
- [ ] Selected MR merged with SHA protection
- [ ] Remaining candidates re-fetched after the merge
- [ ] Next candidate rebased with the `rebase` skill before any second merge
- [ ] Post-rebase candidate re-validated before merging

## Example Prompts

- `Use merge-ready-prs to merge the clean MR first`
- `Merge the ready PRs without stacking them`
- `Check all open GitLab MRs, ask me which green one to merge first, then rebase the next one`
- `Prioritize my current branch if its MR is ready, otherwise merge the next healthy MR`

## Related Skills

- `glab`: use for MR listing, API inspection, approvals, discussions, and merge execution
- `rebase`: use to refresh the next candidate branch onto its target branch before reconsidering it for merge