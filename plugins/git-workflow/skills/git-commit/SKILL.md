---
name: git-commit
description: "Create a conventional commit from selected task changes. Use for commit requests or as the commit step of a delivery workflow."
license: MIT
---

# Git Commit with Conventional Commits

## Overview

Create standardized, semantic git commits using the Conventional Commits specification. Analyze the actual diff to determine appropriate type, scope, and message.

## Conventional Commit Format

```
<type>(scope): #PROJ-123 <description>
```

## Commit Types

| Type       | Purpose                        |
| ---------- | ------------------------------ |
| `feat`     | New feature                    |
| `fix`      | Bug fix                        |
| `docs`     | Documentation only             |
| `style`    | Formatting/style (no logic)    |
| `refactor` | Code refactor (no feature/fix) |
| `perf`     | Performance improvement        |
| `test`     | Add/update tests               |
| `build`    | Build system/dependencies      |
| `ci`       | CI/config changes              |
| `chore`    | Maintenance/misc               |
| `revert`   | Revert commit                  |

## Workflow

Inspect the requested paths, including untracked task files. Set aside unrelated staged entries
before staging and restore them after the commit, preserving unrelated checkout changes too.
For mixed files, stage only relevant hunks using a prepared patch.

### 1. Analyze Diff

```bash
# If files are staged, use staged diff
git diff --staged

# If nothing staged, use working tree diff
git diff

# Also check status
git status --porcelain
```

### 2. Stage Files (if needed)

If nothing is staged or you want to group changes differently:

```bash
# Stage specific files
git add path/to/file1 path/to/file2

# Stage by pattern
git add *.test.*
git add src/components/*

```

**Never commit secrets** (.env, credentials.json, private keys).

### 3. Generate Commit Message

Analyze the diff to determine:

- **Type**: What kind of change is this?
- **Issue ID**: Optional identifier from Linear, Jira, GitLab, or another tracker (e.g. #PROJ-123)
- **Scope**: What area/module is affected?
- **Description**: One-line summary of what changed (present tense, imperative mood, <72 chars)

### 4. Execute Commit

```bash
# Single line
git commit -m "<type>(<scope>): <description>"
```

When an issue or ticket exists, include its reference in the subject, for example:

```bash
git commit -m "<type>(<scope>): #PROJ-123 <description>"
```

## Best Practices

- One logical change per commit
- Present tense: "add" not "added"
- Imperative mood: "fix bug" not "fixes bug"
- Reference issues: `Closes #123`, `Refs #456`
- Keep description under 72 characters

## Completion

Follow repository commit conventions and hook policy. If a hook fails, fix the demonstrated issue and retry the new
commit. An amendment request belongs to `git-workflow:amend-and-force-push`.

Verify the resulting commit's paths and diff against the selected scope. Report its SHA and subject.
