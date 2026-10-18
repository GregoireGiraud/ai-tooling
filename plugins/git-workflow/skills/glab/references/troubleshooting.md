# glab troubleshooting

Use this page after a command fails. For command flags, check `glab skills get glab` and `glab <command> --help` from the installed binary. The [official CLI command reference](https://docs.gitlab.com/cli/) is the fallback when those are unavailable.

## Version and flags

The scripts in this plugin require `glab >= 1.123.0` and `jq`; they check both on invocation. Compare `glab --version` with that minimum before using a script manually. Upgrade through the user's normal package path when authorized; do not guess replacement flags on an older binary.

Flags belong to particular subcommands. In 1.123.0, `glab mr list` defaults to open MRs and accepts `--all`, `--merged`, or `--closed`, but not `--state`. It accepts `--jq` with JSON output. `glab api` has no `--jq`: use `glab api <endpoint> | jq '<filter>'`. Check `glab <command> --help` before using flags copied from `gh` or another `glab` subcommand.

## Authentication, project, and network

- Run `glab auth status` and check its exit code. Do not print the token. An environment token may override the stored configuration.
- Target an explicit project with `-R <project-url>` for commands that support it. For `glab api`, use `--hostname` and a project ID or run from the target repository when using `:id` placeholders. On a 404, check the host, project path, IID versus global ID, and endpoint before retrying.
- If DNS, a timeout, or authentication fails, preserve the error and treat the remote state as unknown. A connected GitLab tool can be a fallback when CLI access cannot be restored. Verify the same project and identifier through the fallback.
- If `glab` cannot write under its config directory in a sandbox, use a writable `XDG_CONFIG_HOME` only when authentication is already supplied by the environment, or obtain an appropriate writable path. Do not copy or expose credentials to work around the error.

## API and shell results

For `glab api --paginate`, put `per_page` in the endpoint query string. When sending raw JSON with `--input`, pass `--header 'Content-Type: application/json'` for compatibility with the targeted server and CLI. Use `--raw-field` for free text instead of `--field`, which infers types.

Keep validation commands separate or use `set -o pipefail` for pipelines. Check the status of a failed command before running the next one. A later successful command must not turn `Unknown flag`, an API error, or a failed verification into apparent success.

For a merge request, use `mr-snapshot.sh` to find the current head pipeline and its failed jobs. Inspect a selected job with `ci-job.sh`. An MR with pending, running, or quota-blocked CI is not verified by an older green pipeline.
