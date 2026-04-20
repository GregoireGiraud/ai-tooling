---
name: git-commit
description: 'Execute git commit with conventional commit message analysis, intelligent staging, and message generation. Use when user asks to commit changes, create a git commit, or mentions "/commit". Supports: (1) Auto-detecting type and scope from changes, (2) Generating conventional commit messages from diff, (3) Interactive commit with optional type, scope, or description overrides, (4) Intelligent file staging for logical grouping'
license: MIT
---

# Git Commit with Conventional Commits

## Overview

Create standardized, semantic git commits using the Conventional Commits specification. Analyze the actual diff to determine appropriate type, scope, and message.

## Conventional Commit Format

```text
<type>(scope): #LINEAR-ID <description>
```

## Commit Types

| Type | Purpose |
| --- | --- |
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `style` | Formatting or style without logic changes |
| `refactor` | Code refactor without feature or fix |
| `perf` | Performance improvement |
| `test` | Add or update tests |
| `build` | Build system or dependencies |
| `ci` | CI or config changes |
| `chore` | Maintenance or misc |
| `revert` | Revert commit |

## Workflow

### 1. Analyze Diff

```bash
git diff --staged
git diff
git status --porcelain
```

If files are staged, prefer the staged diff. If nothing is staged, inspect the working tree diff.

### 2. Stage Files If Needed

If nothing is staged or you want to group changes differently:

```bash
git add path/to/file1 path/to/file2
git add *.test.*
git add src/components/*
git add -p
```

Never commit secrets such as `.env`, `credentials.json`, or private keys.

### 3. Generate Commit Message

Analyze the diff to determine:

- type
- optional Linear id such as `#QLY-123`
- scope
- one-line description in present tense and imperative mood under 72 characters

### 4. Execute Commit

```bash
git commit -m "<type>(<scope>): #QLY-123 <description>"
```

## Best Practices

- one logical change per commit
- present tense: `add` not `added`
- imperative mood: `fix bug` not `fixes bug`
- reference issues with `Closes #QLY-123` or `Refs #QLY-456` when relevant
- keep description under 72 characters

## Git Safety Protocol

- never update git config
- never run destructive commands such as force push or hard reset without explicit request
- never skip hooks with `--no-verify` unless the user asks
- never force push to `main` or `master`
- if commit fails due to hooks, fix and create a new commit instead of amending