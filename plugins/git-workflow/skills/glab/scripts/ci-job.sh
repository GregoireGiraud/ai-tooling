#!/usr/bin/env bash
# Download a CI job's log or artifacts once into the local cache, then print where they are.
# Finished jobs are cached; running jobs are fetched fresh on every call.
#
# Usage:
#   ci-job.sh <repo-dir> <job-id> [--tail <lines>]   log (ANSI codes and CI timestamps stripped)
#   ci-job.sh <repo-dir> <job-id> --artifact <path>  one file from the job's artifacts archive
#   ci-job.sh <repo-dir> <job-id> --artifacts        the whole artifacts archive (zip)
# Job IDs come from the "failed_jobs" or jobs.json output of mr-snapshot.sh.

source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

[[ $# -ge 2 ]] || die "usage: ci-job.sh <repo-dir> <job-id> [--tail <lines> | --artifact <path> | --artifacts]"
repo_dir="$1" job_id="$2"
shift 2
mode=trace tail_lines=60 artifact_path=""
while [[ $# -gt 0 ]]; do
    case "$1" in
        --tail) tail_lines="${2:?--tail needs a number}"; shift ;;
        --artifact) mode=artifact; artifact_path="${2:?--artifact needs a path inside the archive}"; shift ;;
        --artifacts) mode=archive ;;
        *) die "unknown option: $1" ;;
    esac
    shift
done
require_number "job ID" "$job_id"
require_number "--tail" "$tail_lines"

require_glab
resolve_repo "$repo_dir"
dir="$(cache_root)/jobs/$job_id"
mkdir -p "$dir"

gl_api_to_file "jobs/$job_id" "$dir/job.json"
status="$(jq -r '.status' "$dir/job.json")"
finished=false
[[ "$status" =~ ^(success|failed|canceled|skipped|manual)$ ]] && finished=true

case "$mode" in
    trace)
        if ! $finished || [[ ! -s "$dir/trace.log" ]]; then
            gl_api_to_file "jobs/$job_id/trace" "$dir/trace.raw"
            sed -E 's/\x1b\[[0-9;]*[A-Za-z]//g; s/\r$//; s/^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z [0-9]{2}[EO]\+? ?//; /section_(start|end):[0-9]+:/d' \
                "$dir/trace.raw" >"$dir/trace.log"
            rm -f "$dir/trace.raw"
        fi
        jq -c --arg log "$dir/trace.log" '{id, name, stage, status, failure_reason, web_url, log: $log}' "$dir/job.json"
        printf -- '--- last %s lines ---\n' "$tail_lines"
        tail -n "$tail_lines" "$dir/trace.log"
        ;;
    artifact)
        jq -e '.artifacts_file != null' "$dir/job.json" >/dev/null || die "job $job_id has no artifacts archive"
        target="$dir/artifacts/$artifact_path"
        mkdir -p "$(dirname "$target")"
        if ! $finished || [[ ! -s "$target" ]]; then
            path_enc="$(jq -rn --arg p "$artifact_path" '$p | split("/") | map(@uri) | join("/")')"
            gl_api_to_file "jobs/$job_id/artifacts/$path_enc" "$target"
        fi
        printf '%s\n' "$target"
        ;;
    archive)
        jq -e '.artifacts_file != null' "$dir/job.json" >/dev/null || die "job $job_id has no artifacts archive"
        if ! $finished || [[ ! -s "$dir/artifacts.zip" ]]; then
            gl_api_to_file "jobs/$job_id/artifacts" "$dir/artifacts.zip"
        fi
        printf '%s\n' "$dir/artifacts.zip"
        unzip -l "$dir/artifacts.zip" 2>/dev/null | sed -n '4,$p' | head -n -2 || true
        ;;
esac
