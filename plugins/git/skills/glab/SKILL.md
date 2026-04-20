---
name: glab
description: Expert guidance for using the GitLab CLI (glab) to manage GitLab issues, merge requests, CI/CD pipelines, repositories, and other GitLab operations from the command line. Use this skill when the user needs to interact with GitLab resources or perform GitLab workflows.
---

# GitLab CLI (glab) Skill

Provides guidance for using `glab`, the official GitLab CLI, to perform GitLab operations from the terminal.

## When to Use This Skill

Invoke when the user needs to:
- create, review, or manage merge requests
- work with GitLab issues
- monitor or trigger CI/CD pipelines
- clone or manage repositories
- perform any GitLab operation from the command line

## Prerequisites

Verify glab installation before executing commands:

```bash
glab --version
```

If not installed, inform the user and provide platform-specific installation guidance.

## Authentication Quick Start

Most glab operations require authentication:

```bash
glab auth login
glab auth status
glab auth login --hostname gitlab.example.org

export GITLAB_TOKEN=your-token
export GITLAB_HOST=gitlab.example.org
```

## Core Workflows

### Creating a Merge Request

```bash
git push -u origin feature-branch
glab mr create --title "Add feature" --description "Implements X"
glab mr create --title "Fix bug" --reviewer=alice,bob --label="bug,urgent"
```

### Reviewing Merge Requests

```bash
glab mr list --reviewer=@me
glab mr checkout <mr-number>
glab mr approve <mr-number>
glab mr note <mr-number> -m "Please update tests"
```

### Managing Issues

```bash
glab issue create --title "Bug in login" --label=bug
glab mr create --title "Fix login" --description "Closes #<issue-number>"
glab issue list --assignee=@me
```

### Monitoring CI/CD

```bash
glab pipeline ci view
glab ci status
glab ci trace
glab ci retry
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
glab repo clone gitlab.example.org/owner/repo
```

### Listing Unresolved MR Comments

```bash
glab api "projects/:id/merge_requests/{mr}/discussions?per_page=100" | jq '[.[] | select(.notes[0].resolvable == true and .notes[0].resolved == false) | {id: .notes[0].id, body: .notes[0].body[0:100], path: .notes[0].position.new_path, line: .notes[0].position.new_line}]'
```

### Automation and Scripting

Use JSON output for parsing:

```bash
glab mr list --output=json | jq '.[] | .title'
```

### Replying to MR Notes or Threads

`glab mr note` creates standalone comments. To reply within a discussion thread, use the API:

```bash
glab api "projects/:id/merge_requests/{mr}/discussions" | jq '.[] | select(.notes[].id == {note_id}) | .id'
glab api --method POST "projects/:id/merge_requests/{mr}/discussions/{discussion_id}/notes" --field body="Your reply"
```

## Using the API Command

The `glab api` command provides direct GitLab API access:

```bash
glab api projects/:id/merge_requests
glab api "projects/:id/jobs?per_page=100"
glab api --paginate "projects/:id/pipelines/123/jobs?per_page=100"
glab api --method POST projects/:id/issues --field title="Bug" --field description="Details"
```

Pagination uses query parameters in the URL, not CLI flags.

## Best Practices

1. verify authentication before executing commands with `glab auth status`
2. use `--help` to explore options with `glab <command> --help`
3. link MRs to issues using `Closes #123` in the MR description
4. lint CI config before pushing with `glab ci lint`
5. check repository context when commands fail with `git remote -v`

## Common Commands Quick Reference

**Merge Requests:**
- `glab mr list --assignee=@me` for your assigned MRs
- `glab mr list --reviewer=@me` for MRs to review
- `glab mr create` to create a new MR
- `glab mr checkout <number>` to test an MR locally
- `glab mr approve <number>` to approve an MR
- `glab mr merge <number>` to merge an approved MR

**Issues:**
- `glab issue list` to list issues
- `glab issue create` to create an issue
- `glab issue close <number>` to close an issue

**CI/CD:**
- `glab pipeline ci view` to watch a pipeline
- `glab ci status` to check status
- `glab ci lint` to validate `.gitlab-ci.yml`
- `glab ci retry` to retry a failed pipeline

**Repository:**
- `glab repo clone owner/repo` to clone a repository
- `glab repo view` to view repo details
- `glab repo fork` to fork a repository

## Common Issues Quick Fixes

**`command not found: glab`** means glab is not installed or not on `PATH`.

**`401 Unauthorized`** usually means `glab auth login` is needed.

**`404 Project Not Found`** usually means the repository name or access permissions are wrong.

**`not a git repository`** means you need to move into the repository or use `-R owner/repo`.

**`source branch already has a merge request`** means an MR already exists and can be found with `glab mr list`.

## Notes

- glab auto-detects repository context from Git remotes
- many commands support `--web` to open in the browser
- use `--output=json` for scripting and automation
- multiple GitLab accounts can be authenticated simultaneously
- commands respect Git configuration and current repository context