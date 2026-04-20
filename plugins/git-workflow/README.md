# Git Workflow

The `git-workflow` plugin packages personal Git and GitLab workflows as reusable Copilot skills.

## Components

- `skills/amend-and-force-push/SKILL.md`
- `skills/branch-commit-and-create-pr/SKILL.md`
- `skills/git-commit/SKILL.md`
- `skills/glab/SKILL.md`
- `skills/glab/references/commands-detailed.md`
- `skills/glab/references/quick-reference.md`
- `skills/glab/references/troubleshooting.md`
- `skills/merge-ready-prs/SKILL.md`
- `skills/rebase/SKILL.md`

## Use When

- amending a pushed single-commit branch and force-pushing review updates
- rebasing a branch onto its base before or after review iterations
- creating conventional commits from real diffs
- preparing a branch, commit, push, and merge request workflow for a ticket
- merging only genuinely ready GitLab merge requests and then refreshing the next candidate
- using `glab` to work with merge requests, issues, and CI from the terminal

## Scope

This plugin groups personal repository workflow helpers in one place so they can be reused across projects instead of being copied around manually. The skill folders are promoted directly from the source-of-truth set in `.copilot/skills`.