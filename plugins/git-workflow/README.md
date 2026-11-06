# Git Workflow

**Version: 0.14.0** | [ai-tooling marketplace](../..)

Manage Git, GitLab, and tickets with reusable workflows in Codex, Copilot, and Claude Code.

## Components

| Name                                                                       | Type  | Description                                               |
| -------------------------------------------------------------------------- | ----- | --------------------------------------------------------- |
| [create-ticket](skills/create-ticket/SKILL.md)                             | Skill | Clarify, create, or revise tickets with useful visuals    |
| [implement](skills/implement/SKILL.md)                                     | Skill | Implement a plan or ticket through review and MR delivery |
| [amend-and-force-push](skills/amend-and-force-push/SKILL.md)               | Skill | Update a published commit                                 |
| [branch-commit-and-create-pr](skills/branch-commit-and-create-pr/SKILL.md) | Skill | Create a branch, commit, and visual MR                    |
| [git-commit](skills/git-commit/SKILL.md)                                   | Skill | Create a conventional commit                              |
| [rebase](skills/rebase/SKILL.md)                                           | Skill | Synchronize a branch with its base                        |
| [merge-ready-prs](skills/merge-ready-prs/SKILL.md)                         | Skill | Merge MRs that are actually ready                         |
| [get-mr-comments](skills/get-mr-comments/SKILL.md)                         | Skill | Retrieve exact GitLab discussions                         |
| [address-mr-review](skills/address-mr-review/SKILL.md)                     | Skill | Address authorized review feedback                        |
| [mr-implementation-notes](skills/mr-implementation-notes/SKILL.md)         | Skill | Manage private implementation notes on an MR              |
| [feedback-inbox](skills/feedback-inbox/SKILL.md)                           | Skill | Capture human feedback                                    |
| [feedback-chronicle](skills/feedback-chronicle/SKILL.md)                   | Skill | Analyze feedback and propose rules                        |
| [feedback-record](skills/feedback-record/SKILL.md)                         | Skill | Record validated rules                                    |
| [feedback-preflight](skills/feedback-preflight/SKILL.md)                   | Skill | Check applicable feedback rules                           |
| [glab](skills/glab/SKILL.md)                                               | Skill | Use the GitLab CLI with tested MR and CI scripts          |
| [Codex hook](com.openai/hooks.json)                                        | Hook  | Declare Git context for a compatible Codex client         |
| [Copilot hook](com.github.copilot/hooks/hooks.json)                        | Hook  | Load Git context at Copilot session start                 |
| [Claude hook](hooks/hooks.json)                                            | Hook  | Load Git context at Claude Code session start             |
| [git-repo-status](hooks/bash/git-repo-status.sh)                           | Hook  | Provide the shared script for client adapters             |

Skills are discovered automatically from `skills/`. Hooks retain their client-specific formats
and share a script that produces bounded Git and GitLab context. Claude uses
`CLAUDE_PLUGIN_ROOT`; Copilot and Codex use `PLUGIN_ROOT`, with double-quoted
script paths. See [hook verification](../../docs/hook-verification.md).

Codex CLI **0.158.0** loads skills but ignores hooks in Agent Plugins packages: automatic Git
context is not injected. Keeping a legacy manifest alongside the portable one does not restore
loading. The declaration is retained for future support, with no confirmed date.
See [verified compatibility](../../README.md#verified-compatibility-and-codex-limitation).

The branch and MR workflow uses the optional upstream [visual-pr plugin](../../docs/upstream-plugins.md) to compose a concise review description. It creates the GitLab MR directly and prints its URL. The ticket workflow selects useful inline views and may use the optional `show-me` plugin for representation guidance; it also works without that plugin.

The `implement` workflow is selected for implementation requests, including after plan mode.
It requires the separately installed `mattpocock-skills:code-review` skill and subagent support
for independent Standards and Spec reviews, including uncommitted changes. It runs local
validation before delivery, reuses an existing MR with an additional commit, and finishes at
MR creation or update after preparing any useful private implementation notes; CI monitoring
is left to human review. Explicit local-only requests keep delivery local.

## History

### v0.14.0

- Treat a standalone `amend-and-force-push` invocation as authorization to amend, rebase when
  necessary, and push with lease. Preserve plan-only requests and clarify material scope ambiguities.
- Use one workflow with scoped staging, detected base, preservation of unrelated changes,
  and a push lease pinned to the original remote commit.

### v0.13.0

- Add private, line-anchored agent implementation notes that can be published or discarded
  individually after human review.
- Distinguish these explanations from review feedback while preserving human replies in the
  same discussion for `get-mr-comments` and `address-mr-review`.

### v0.12.0

- Use the guidance bundled with the installed `glab` for command syntax, and remove copied
  command catalogs that had drifted from glab 1.123.0.
- Keep GitLab responses compact in MR workflows, document the CLI fallback path, and preserve
  branch lookup errors during MR creation. The session-start hook stays unchanged because
  bundled scripts already check their required version when invoked.

### v0.11.0

- Add tested `glab` scripts that take an absolute repository path: non-interactive MR creation,
  a cached MR snapshot (metadata, discussions, pipeline jobs), discussion replies from a body
  file with verification, and cached CI job logs and artifacts.
- Route `get-mr-comments`, `address-mr-review`, and `branch-commit-and-create-pr` through those
  scripts; forbid `--web` and `--fill` for agents.
- Require glab 1.123.0 or newer and fix the wrong `glab ci artifact <job-id>` reference.
- Amend with `--no-edit` so `amend-and-force-push` never opens an editor.

### v0.10.1

- Route ticket writes through a tracker adapter skill when one exists, otherwise read the
  tracker metadata once before writing, so the first write lands without trial payloads.

### v0.10.0

- Add an implicitly discoverable `implement` skill for agreed plans, tickets, and scoped changes.
- Review uncommitted changes with Matt Pocock's Standards and Spec subagents before MR delivery.
- Reuse existing MRs with an additional commit and finish delivery without monitoring CI.

### v0.9.5

- Raise the `glab` lookup timeout from one to two seconds to reduce spurious `glab timeout` states.
- Run repository summaries and the pipeline and discussion lookups in parallel to keep session start fast.

### v0.9.4

- Force LF line endings for the shared Bash hook on Windows checkouts so WSL can execute it.

### v0.9.3

- Convert a Windows `PLUGIN_ROOT` with `wslpath` when VS Code installed on Windows runs the Copilot hook in WSL.

### v0.9.2

- Make complex ticket behavior easier to understand with proportionate inline visual explanations.
- Keep mockups optional and illustrative, preserve open decisions, and check views against existing mechanisms and user requirements.
- Support requested ticket revisions with concurrent-change checks and saved-content verification.

### v0.9.1

- Emit both Copilot CLI and Claude/VS Code/Codex context fields.
- Test relocated client hooks, root variables, quoting, and file-based input.
- Export a Claude-format compatibility package for VS Code runtimes affected by upstream root expansion bugs.

### v0.9.0

- Create the MR directly and return its URL instead of opening a browser creation flow.
- Use `visual-pr` for the MR description, including its built-in visual-outline guidance; keep `show-me` independently available for explanations.
- Keep one owner for branch, commit, push, and GitLab MR creation.

```diff
- branch → commit → push → browser MR form
+ branch → commit → visual-pr description → push → created GitLab MR URL
```

### v0.8.1

- Adopt Agent Plugins 1.0 and remove the redundant Codex manifest.
- Expose Copilot hooks in its namespace and Codex settings in `extensions.com.openai`.
- Add Claude Code loading through an internal link to the canonical manifest and its native hook.
- Document the Codex CLI 0.158.0 hook-loading limitation.
- Keep repository documentation and metadata in English; ticket workflows follow the requested
  or target-project language and otherwise default to French.

### v0.8.0

- Add `create-ticket` to clarify and create feature or bug tickets through available tracker skills,
  connectors, and tools
- Prefer native harness questions for blocking clarification and fetch context only when requested or
  signalled by the user's input
- Add provider-neutral common, feature, and bug ticket format references
- Report inferred tracker fields after creation without inventing metadata

### v0.7.4

- Use Copilot CLI's documented `bash` hook field and `${PLUGIN_ROOT}` path.

### v0.7.3

- Add a Claude-format compatibility manifest so VS Code expands the plugin root for the Copilot hook.

### v0.7.0

- Capture human MR feedback in a small idempotent inbox shared by review workflows
- Add `feedback-chronicle` to harvest, triage, and propose personal, team, repository, path, and stack rules
- Add `feedback-record` as the explicit storage boundary for validated rules and evidence
- Add `feedback-preflight` to select relevant active rules and run a bounded delegated plan or diff audit
- Store detailed rule, index, inbox, and evidence conventions in the `feedback-record` reference
- Keep review analysis visible in the address workflow while making inbox capture silent
- Group feedback inbox entries by merge request and retain only compact source metadata
- Make Chronicle explicit-only, add interactive triage decisions, and expose `feedback-record`
  for direct user invocation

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
