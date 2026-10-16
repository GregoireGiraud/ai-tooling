---
name: glab
description: Expert guidance for using the GitLab CLI (glab) to manage GitLab issues, merge requests, CI/CD pipelines, repositories, and other GitLab operations from the command line. Use this skill when the user needs to interact with GitLab resources or perform GitLab workflows.
---

# GitLab CLI (glab) Skill

Provides guidance for using `glab`, the official GitLab CLI, to perform GitLab operations from the terminal.

## When to Use This Skill

Invoke when the user needs to:

- Create, review, or manage merge requests
- Work with GitLab issues
- Monitor or trigger CI/CD pipelines
- Clone or manage repositories
- Perform any GitLab operation from the command line

## Prerequisites

The bundled scripts require glab 1.123.0 or newer and `jq`; they stop with an explicit
message otherwise. Older releases lack flags such as `mr create --description-file`.

```bash
glab --version
```

If glab is missing or too old, stop and give the user the upgrade command for their platform
(for example the `.deb` from the GitLab CLI releases page). Do not work around an old version
with ad hoc flags.

## Scripted Recipes (Use These First)

Agents run the scripts in this skill's `scripts/` directory for the operations below. Each
script takes the absolute path of the target repository as its first argument, derives the
GitLab host and project from that repository's `origin` remote, and never depends on the
current directory. This matters in multi-repository workspaces whose root is not a Git
repository.

| Need                                      | Command                                                                        |
| ----------------------------------------- | ------------------------------------------------------------------------------ |
| Create an MR, or find the open one        | `mr-create.sh <repo-dir> <target-branch> <title> <description-file> [--draft]` |
| Read an MR, its discussions and CI jobs   | `mr-snapshot.sh <repo-dir> <mr-iid> [--refresh]`                               |
| Reply in a discussion, optionally resolve | `mr-reply.sh <repo-dir> <mr-iid> <discussion-id> <body-file> [--resolve]`      |
| Read a job log                            | `ci-job.sh <repo-dir> <job-id> [--tail <lines>]`                               |
| Fetch one artifact file or the archive    | `ci-job.sh <repo-dir> <job-id> --artifact <path>` / `--artifacts`              |

- `mr-create.sh` uses the current branch of `<repo-dir>` unless `--source <branch>` is given,
  requires that branch to be on GitLab at the local commit, returns the existing open MR
  instead of creating a duplicate, and prints the created MR as JSON. `--dry-run` prints the
  `glab mr create` command.
- `mr-snapshot.sh` prints one JSON summary (MR state, head pipeline, failed jobs, discussion
  counts) and caches the full responses under `~/.cache/glab-snapshots/<host>/<project>/`.
  Read `review.json`, `discussions.json` or `jobs.json` from the paths it prints instead of
  calling the API again. A rerun only refetches when the MR or its pipeline changed.
- `mr-reply.sh` reads the reply from a file, so Markdown, quotes and backticks need no shell
  escaping. It accepts only a 40-character discussion ID (not a note ID), refuses `--resolve`
  on non-resolvable discussions, and prints the verified discussion state.
- `ci-job.sh` caches finished jobs, strips ANSI codes and CI timestamps from logs, and prints
  the log path plus its last lines. Search that file with grep rather than downloading again.

Rules that apply to every glab call, scripted or not:

- Never use `--web` or `--fill` from an agent: `--web` opens a browser form and creates nothing.
- Pass `-R <https://host/group/project>` to `glab` subcommands outside a script; never rely on
  the current directory to pick the repository.
- Write multi-line bodies (MR descriptions, replies) to a file and pass the file.
- Do not poll pipelines in shell loops. Run `mr-snapshot.sh` again when the user asks for a
  status update or after a meaningful wait; it is cheap when nothing changed.
- `glab api --output` selects `json` or `ndjson`; redirect stdout to save a file.
- On a 404, check the project path and the ID type (IID vs global ID, discussion vs note)
  before retrying; repeating the same call will not help.

## Authentication Quick Start

Most glab operations require authentication:

```bash
# Interactive authentication
glab auth login

# Check authentication status
glab auth status

# For self-hosted GitLab
glab auth login --hostname gitlab.example.org

# Using environment variables
export GITLAB_TOKEN=your-token
export GITLAB_HOST=gitlab.example.org  # for self-hosted
```

## Core Workflows

### Creating a Merge Request

```bash
# 1. Ensure branch is pushed
git -C "$repo_dir" push -u origin feature-branch

# 2. Create MR (description in a file, no prompt, no browser)
scripts/mr-create.sh "$repo_dir" develop "feat(scope): add feature" "$description_file"

# Reviewers and labels: add them after creation
glab mr update <iid> -R "$repo_url" --reviewer=alice,bob --label="bug,urgent"
```

### Reviewing Merge Requests

```bash
# 1. List MRs awaiting your review
glab mr list --reviewer=@me

# 2. Checkout MR locally to test
glab mr checkout <mr-number>

# 3. After testing, approve
glab mr approve <mr-number>

# 4. Add review comments
glab mr note <mr-number> -m "Please update tests"
```

### Managing Issues

```bash
# Create issue with labels
glab issue create --title "Bug in login" --label=bug

# Link MR to issue
glab mr create --title "Fix login" --description "Closes #<issue-number>"

# List your assigned issues
glab issue list --assignee=@me
```

### Monitoring CI/CD

```bash
# Watch pipeline in progress
glab pipeline ci view

# Check pipeline status
glab ci status

# View logs if failed
glab ci trace

# Retry failed pipeline
glab ci retry

# Lint CI config before pushing
glab ci lint
```

## Common Patterns

### Working Outside Repository Context

When not in a Git repository, specify the repository:

```bash
glab mr list -R owner/repo
glab issue list -R owner/repo
```

### Self-Hosted GitLab

Set hostname for all commands:

```bash
export GITLAB_HOST=gitlab.example.org
# or per-command
glab repo clone gitlab.example.org/owner/repo
```

### Listing Unresolved MR Comments

Run `scripts/mr-snapshot.sh <repo-dir> <mr-iid>` and read `unresolved_discussions` from the
`review.json` file it prints.

### Automation and Scripting

Use JSON output for parsing:

```bash
glab mr list --output=json | jq '.[] | .title'
```

### Session-start MR Context

The bundled session-start hook performs a bounded, read-only lookup for the current branch:

```bash
glab mr list --source-branch=<branch> --per-page=1 --output=json
```

It uses that response to expose the MR number. When the session contains exactly one repository,
it may make bounded API calls to `glab api projects/<project-id>/merge_requests/<iid>` and
`glab api projects/<project-id>/merge_requests/<iid>/discussions?per_page=100` for the pipeline
status and the number of unresolved human review threads. With multiple repositories, it only
performs the branch-filtered list lookup for each repository and does not fetch pipeline or
comment details. The resulting context uses short phrases such as `MR opened: !123, 2 unresolved
comments, CI green` or `No MR opened`.

The hook is best-effort and does not block the session. Treat `glab-unavailable`, `glab-auth`, and
`glab-timeout` as context statuses; run the relevant command again when the workflow needs exact
MR details. The unresolved-comment count is a summary, not a replacement for retrieving full
review discussions.

### Replying to MR Notes/Threads

`glab mr note` creates standalone comments. To reply within a discussion thread, take the
`discussion_id` from `review.json` (see `mr-snapshot.sh`), write the reply to a file, then:

```bash
scripts/mr-reply.sh "$repo_dir" 1013 5356c3552e72e7b4c49276eb4dacfe3efe5c2c5c "$reply_file"
```

The script posts with `--raw-field`. `--field` would infer types from the body (numbers,
`true`, `@file`, JSON), so never use it for free text.

### Using the API Command

The `glab api` command provides direct GitLab API access:

```bash
# Basic API call
glab api projects/:id/merge_requests

# IMPORTANT: Pagination uses query parameters in URL, NOT flags
# ❌ WRONG: glab api --per-page=100 projects/:id/jobs
# ✓ CORRECT: glab api "projects/:id/jobs?per_page=100"

# Auto-fetch all pages
glab api --paginate "projects/:id/pipelines/123/jobs?per_page=100"

# POST with data
glab api --method POST projects/:id/issues --field title="Bug" --field description="Details"
```

## Best Practices

1. **Verify authentication** before executing commands: `glab auth status`
2. **Use `--help`** to explore command options: `glab <command> --help`
3. **Link MRs to issues** using "Closes #123" in MR description
4. **Lint CI config** before pushing: `glab ci lint`
5. **Check repository context** when commands fail: `git remote -v`

## Common Commands Quick Reference

**Merge Requests:**

- `glab mr list --assignee=@me` - Your assigned MRs
- `glab mr list --reviewer=@me` - MRs for you to review
- `glab mr create` - Create new MR
- `glab mr checkout <number>` - Test MR locally
- `glab mr approve <number>` - Approve MR
- `glab mr merge <number>` - Merge approved MR

**Issues:**

- `glab issue list` - List all issues
- `glab issue create` - Create new issue
- `glab issue close <number>` - Close issue

**CI/CD:**

- `glab pipeline ci view` - Watch pipeline
- `glab ci status` - Check status
- `glab ci lint` - Validate .gitlab-ci.yml
- `glab ci retry` - Retry failed pipeline

**Repository:**

- `glab repo clone owner/repo` - Clone repository
- `glab repo view` - View repo details
- `glab repo fork` - Fork repository

## Progressive Disclosure

For detailed command documentation, refer to:

- **references/commands-detailed.md** - Comprehensive command reference with all flags and options
- **references/quick-reference.md** - Condensed command cheat sheet
- **references/troubleshooting.md** - Detailed error scenarios and solutions

Load these references when:

- User needs specific flag or option details
- Troubleshooting authentication or connection issues
- Working with advanced features (API, schedules, variables, etc.)

## Common Issues Quick Fixes

**"command not found: glab"** - Install glab or verify PATH

**"401 Unauthorized"** - Run `glab auth login`

**"404 Project Not Found"** - Verify repository name and access permissions

**"not a git repository"** - Navigate to repo or use `-R owner/repo` flag

**"source branch already has a merge request"** - Use `glab mr list` to find existing MR

For detailed troubleshooting, load **references/troubleshooting.md**.

## Notes

- glab auto-detects repository context from the current directory's Git remote; agents pass
  `-R` or use the scripts instead
- `--web` opens a browser and is for humans only
- Use `--output=json` for scripting and automation
- Multiple GitLab accounts can be authenticated simultaneously
- Commands respect Git configuration and current repository context
