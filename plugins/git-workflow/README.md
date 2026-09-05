# Git Workflow

**Version: 0.6.0** | [ai-tooling marketplace](../..)

The `git-workflow` plugin packages personal Git and GitLab workflows as reusable Copilot skills.

## Components

| Name                                                                       | Type  | Description                                                                |
| -------------------------------------------------------------------------- | ----- | -------------------------------------------------------------------------- |
| [amend-and-force-push](skills/amend-and-force-push/SKILL.md)               | Skill | Update pushed commits with review feedback                                 |
| [branch-commit-and-create-pr](skills/branch-commit-and-create-pr/SKILL.md) | Skill | Prepare a branch, commit, and open a merge request with an optional ticket |
| [git-commit](skills/git-commit/SKILL.md)                                   | Skill | Create conventional commits from diffs                                     |
| [rebase](skills/rebase/SKILL.md)                                           | Skill | Sync branch with base (with conflict handling)                             |
| [merge-ready-prs](skills/merge-ready-prs/SKILL.md)                         | Skill | Merge genuinely ready GitLab MRs                                           |
| [get-mr-comments](skills/get-mr-comments/SKILL.md)                         | Skill | Retrieve exact GitLab review discussions with stable identifiers           |
| [address-mr-review](skills/address-mr-review/SKILL.md)                     | Skill | Analyze and address approved MR feedback with guarded mutations            |
| [glab](skills/glab/SKILL.md)                                               | Skill | GitLab CLI integration with quick references and troubleshooting           |
| [Codex hook](hooks/hooks.json)                                             | Hook  | Load repository status on Codex session start                              |
| [Copilot hook](hooks/copilot-hooks.json)                                   | Hook  | Load repository status on Copilot session start                            |
| [git-repo-status](hooks/bash/git-repo-status.sh)                           | Hook  | Load bounded Git and GitLab MR context through both hook adapters          |

## Scope

This plugin groups personal repository workflow helpers in one place so they can be reused across projects instead of being copied around manually. The skill folders are exposed through the portable .agents/skills layout and retained inside this plugin for self-contained packaging.

## Changelog

### v0.6.0

- Use each repository's explicit GitLab remote when the hook runs from an umbrella directory
- Count unresolved human review threads and fetch pipeline status only in a single-repository context
- Keep multi-repository context lightweight and render repository summaries on separate lines
- Use concise sentence-style context with repository counts, multiline summaries, and explicit
  `No MR opened` / `MR lookup unavailable` states
- Use bounded one-second `glab` lookups as best-effort session context, including auth and timeout
  diagnostics without blocking the session

### v0.5.0

- Preserve complete unresolved discussions and standalone notes in `get-mr-comments`
- Add the `address-mr-review` orchestration skill with explicit approval and resolution boundaries
- Document guarded `glab` mechanics for replying to, resolving, and verifying GitLab discussions

### v0.4.3

- Bundle the Linear MCP for Copilot and Codex
- Add a Codex-compatible session-start Git status hook

### v0.4.4

- Remove the bundled Linear MCP and its default external dependency
- Support branch and commit workflows without a ticket

### v0.4.1

- Keep reusable skill paths portable across Copilot and Codex surfaces and use host-neutral clarification guidance

### v0.4.0

- Add the `get-mr-comments` skill for retrieving threaded and unresolved GitLab MR review comments with `glab` and `jq`

### v0.3.1

- session-start hook resolves the bundled script from the installed plugin cache instead of assuming the source repo path
- git status hook script should be committed with the executable bit so fresh installs stay runnable

### v0.3.0

- Git repository status hook displays current branch & status on session start

### v0.2.0

- Core Git workflow skills (amend, commit, rebase, merge-ready-prs)
- glab CLI integration with quick references
