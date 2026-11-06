---
name: glab
description: Use the GitLab CLI for issues, merge requests, reviews, pipelines, releases, and project operations. Read when a task touches GitLab; this plugin adds repository-safe scripts and compact output guidance to glab's bundled skill.
---

# GitLab CLI

Use `glab` for GitLab operations. The scripts bundled here require `glab >= 1.123.0` and `jq`; each script checks those dependencies when invoked. Check `glab --version` once when starting an interactive GitLab task, or rely on the script's check. If the version is too old, report the required version or use an authorized upgrade path. Do not run a separate version check in the session-start hook: its bounded MR lookup does not need the newer script flags.

For command syntax, check the relevant `glab <command> --help`. The installed CLI also ships a version-matched reference: save `glab skills get glab` to a temporary file and read only the relevant section when help does not settle a workflow question. If `glab skills get` is unavailable, use `--help` and the [official CLI documentation](https://docs.gitlab.com/cli/). This plugin keeps only its own workflow and scripts, instead of copied command catalogs.

## Repository-scoped scripts

Set `glab_skill_dir` to the absolute directory containing this loaded skill's `SKILL.md`.
Call bundled scripts as `bash "$glab_skill_dir/scripts/<script>.sh" ...`. Callers in another
plugin resolve this loaded skill rather than walking between package directories or selecting
a cache version. Each script accepts an absolute repository directory, derives its GitLab
project from `origin`, and checks the installed CLI version. Use these before assembling
equivalent API calls:

| Need                                            | Command                                                                                         |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| Create an MR or find its existing open MR       | `scripts/mr-create.sh <repo-dir> <target-branch> <title> <description-file> [--draft]`          |
| Read one MR, reviews, and its head pipeline     | `scripts/mr-snapshot.sh <repo-dir> <mr-iid> [--refresh]`                                        |
| Reply to a discussion and optionally resolve it | `scripts/mr-reply.sh <repo-dir> <mr-iid> <discussion-id> <body-file> [--resolve]`               |
| Read a job trace or artifact                    | `scripts/ci-job.sh <repo-dir> <job-id> [--tail <lines>]` or `--artifact <path>` / `--artifacts` |

`mr-create.sh` checks that the pushed source branch matches the local commit and returns an existing open MR instead of creating another. `mr-snapshot.sh` prints a small summary and caches complete responses under `~/.cache/glab-snapshots/`; read its `review.json`, `discussions.json`, or `jobs.json` only when the task needs those details. `ci-job.sh` caches completed job traces and prints the trace path plus a bounded tail.

For commands outside these scripts, pass `-R <project-url>` where the subcommand supports it. `glab api` selects its host with `--hostname`; run it from the target repository when using `:id` placeholders. Write multiline bodies to a file and use the input supported by that subcommand, such as `--description-file` or stdin. Use noninteractive commands; `--web`, `--fill`, `glab ci view`, and `glab ci trace` do not suit this agent workflow. Read [troubleshooting](references/troubleshooting.md) when authentication, DNS, sandbox writes, or API responses fail.

## Small, reliable reads

- Identify the project, branch or IID, and required fields before fetching. For an MR list, filter at the server (`--source-branch`, `--reviewer`, or another supported flag), bound `--per-page`, and project fields before printing. In `glab 1.123.0`, `mr list` supports `--jq`; `glab api` does not, so pipe API JSON to `jq`.
- For one MR, start with `mr-snapshot.sh` and its summary. Fetch raw discussions, diffs, or job traces only for the selected MR and only when needed. For a batch of MR descriptions, enumerate target IIDs once, keep source responses in files, and print compact per-MR facts. Each MR still needs its own source review and a post-write comparison of its description.
- When a client exposes a tool catalog such as `ALL_TOOLS`, filter it by exact name prefix and print names only. Inspect descriptions for the one or two selected tools.
- Capture each command's exit status before the next command. Use `set -o pipefail` for validation pipelines, or check each result separately. An `Unknown flag` or failed API call must never be hidden by a later successful command.
- An MR is ready only after checking the pipeline attached to its current head SHA. A running pipeline or an earlier green pipeline does not establish readiness. Recheck after a meaningful wait; do not poll in a tight loop.

If `glab` fails, diagnose the error before switching tools. A connector can be a fallback for a real CLI access failure; preserve the same project, IID or SHA checks and publication boundary. Retry `glab` when the cause has been resolved.
