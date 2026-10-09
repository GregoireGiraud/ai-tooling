#!/usr/bin/env bash
set -u

readonly GLAB_TIMEOUT='2s'

# Wrapper for git commands with timeout protection
git_timeout() {
    timeout 1 git "$@" 2>/dev/null
}

# Run glab under the timeout and store its output and exit code in the given directory
run_glab() {
    local name="$1"
    local result_dir="$2"
    local output=""
    local exit_code=0
    shift 2

    output="$(timeout --kill-after=0.1 "$GLAB_TIMEOUT" glab "$@" 2>&1)"
    exit_code=$?
    printf '%s' "$output" >"$result_dir/$name.out"
    printf '%s' "$exit_code" >"$result_dir/$name.code"
}

emit_continue() {
    printf '%s\n' '{"continue":true}'
}

emit_context() {
    local context="$1"

    HOOK_CONTEXT="$context" python3 <<'PY'
import json
import os

# Copilot CLI reads the top-level field; Claude, VS Code Local, and Codex read the nested field.
print(json.dumps({
    "additionalContext": os.environ["HOOK_CONTEXT"],
    "hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": os.environ["HOOK_CONTEXT"],
    }
}))
PY
}

glab_failure_status() {
    local exit_code="$1"
    local output="$2"
    local normalized_output="${output,,}"

    if [[ "$exit_code" -eq 124 || "$exit_code" -eq 137 ]]; then
        printf '%s\n' 'timeout'
    elif [[ "$normalized_output" == *'401'* || "$normalized_output" == *'unauthorized'* || "$normalized_output" == *'authentication'* || "$normalized_output" == *'not authenticated'* ]]; then
        printf '%s\n' 'auth'
    else
        printf '%s\n' 'unavailable'
    fi
}

parse_mr_list() {
    local payload="$1"

    printf '%s' "$payload" | python3 -c '
import json
import sys

try:
    merge_requests = json.load(sys.stdin)
except (json.JSONDecodeError, TypeError):
    print("invalid")
    raise SystemExit(0)

if not isinstance(merge_requests, list) or not merge_requests:
    print("none")
    raise SystemExit(0)

merge_request = merge_requests[0]
iid = merge_request.get("iid")
project_id = merge_request.get("project_id")
if iid is None or project_id is None:
    print("invalid")
    raise SystemExit(0)

print(f"found\t!{iid}\t{project_id}")
'
}

parse_unresolved_comments() {
    local payload="$1"

    printf '%s' "$payload" | python3 -c '
import json
import sys

try:
    discussions = json.load(sys.stdin)
except (json.JSONDecodeError, TypeError):
    print("invalid")
    raise SystemExit(0)

if not isinstance(discussions, list):
    print("invalid")
    raise SystemExit(0)

unresolved_count = 0
for discussion in discussions:
    if not isinstance(discussion, dict):
        continue
    notes = discussion.get("notes")
    if not isinstance(notes, list):
        continue
    if any(
        isinstance(note, dict)
        and note.get("system") is False
        and note.get("resolvable") is True
        and note.get("resolved") is False
        for note in notes
    ):
        unresolved_count += 1

print(unresolved_count)
'
}

pipeline_context() {
    local status="$1"

    case "$status" in
        success)
            printf '%s' 'CI green'
            ;;
        failed)
            printf '%s' 'CI red'
            ;;
        running|pending|created|preparing|waiting_for_resource)
            printf '%s' 'CI running'
            ;;
        canceled|cancelled)
            printf '%s' 'CI canceled'
            ;;
        manual)
            printf '%s' 'CI manual'
            ;;
        skipped)
            printf '%s' 'CI skipped'
            ;;
        none)
            printf '%s' 'No CI pipeline'
            ;;
        unknown)
            printf '%s' 'CI status unknown'
            ;;
        *)
            printf 'CI %s' "$status"
            ;;
    esac
}

parse_mr_details() {
    local payload="$1"

    printf '%s' "$payload" | python3 -c '
import json
import sys

try:
    merge_request = json.load(sys.stdin)
except (json.JSONDecodeError, TypeError):
    print("invalid")
    raise SystemExit(0)

pipeline = merge_request.get("head_pipeline") or merge_request.get("pipeline")
if not isinstance(pipeline, dict):
    print("none")
else:
    print(str(pipeline.get("status") or "unknown"))
'
}

mr_context() {
    local repo_root="$1"
    local include_pipeline="$2"
    local branch="$3"
    local remote_url=""
    local list_output=""
    local list_exit_code=0
    local parsed=""
    local found=""
    local iid=""
    local project_id=""
    local details_output=""
    local details_exit_code=0
    local pipeline_status=""
    local pipeline_context_value=""
    local comments_output=""
    local comments_exit_code=0
    local unresolved_comments_count=""
    local comments_context_value=""
    local result_dir=""

    if [[ "$branch" == 'detached' ]]; then
        printf '%s\n' 'MR: unavailable(detached)'
        return 0
    fi

    remote_url="$(git_timeout -C "$repo_root" remote get-url origin)"
    if [[ -z "$remote_url" || "${remote_url,,}" != *'gitlab'* ]]; then
        return 0
    fi

    if ! command -v glab >/dev/null 2>&1; then
        printf '%s\n' 'MR lookup unavailable (glab not installed)'
        return 0
    fi

    list_output="$(timeout --kill-after=0.1 "$GLAB_TIMEOUT" glab mr list --repo "$remote_url" --source-branch="$branch" --per-page=1 --output=json 2>&1)"
    list_exit_code=$?
    if [[ "$list_exit_code" -ne 0 ]]; then
        printf 'MR lookup unavailable (glab %s)\n' "$(glab_failure_status "$list_exit_code" "$list_output")"
        return 0
    fi

    parsed="$(parse_mr_list "$list_output")"
    if [[ "$parsed" == 'none' ]]; then
        printf '%s\n' 'No MR opened'
        return 0
    fi
    if [[ "$parsed" == 'invalid' ]]; then
        printf '%s\n' 'MR lookup unavailable (glab invalid response)'
        return 0
    fi

    IFS=$'\t' read -r found iid project_id <<<"$parsed"

    if [[ "$include_pipeline" != 'true' ]]; then
        printf 'MR opened: %s\n' "$iid"
        return 0
    fi

    result_dir="$(mktemp -d)"
    run_glab details "$result_dir" api "projects/$project_id/merge_requests/${iid#!}" &
    run_glab comments "$result_dir" api "projects/$project_id/merge_requests/${iid#!}/discussions?per_page=100" &
    wait
    details_output="$(<"$result_dir/details.out")"
    details_exit_code="$(<"$result_dir/details.code")"
    comments_output="$(<"$result_dir/comments.out")"
    comments_exit_code="$(<"$result_dir/comments.code")"
    rm -rf "$result_dir"

    if [[ "$details_exit_code" -ne 0 ]]; then
        pipeline_context_value="CI unavailable (glab $(glab_failure_status "$details_exit_code" "$details_output"))"
    else
        pipeline_status="$(parse_mr_details "$details_output")"
        if [[ "$pipeline_status" == 'invalid' ]]; then
            pipeline_status='unavailable'
        fi
        pipeline_context_value="$(pipeline_context "$pipeline_status")"
    fi

    if [[ "$comments_exit_code" -ne 0 ]]; then
        comments_context_value="unresolved comments unavailable (glab $(glab_failure_status "$comments_exit_code" "$comments_output"))"
    else
        unresolved_comments_count="$(parse_unresolved_comments "$comments_output")"
        if [[ "$unresolved_comments_count" == 'invalid' ]]; then
            comments_context_value='unresolved comments unavailable (invalid glab response)'
        elif [[ "$unresolved_comments_count" -eq 0 ]]; then
            comments_context_value='no unresolved comments'
        elif [[ "$unresolved_comments_count" -eq 1 ]]; then
            comments_context_value='1 unresolved comment'
        else
            comments_context_value="$unresolved_comments_count unresolved comments"
        fi
    fi

    printf 'MR opened: %s, %s, %s\n' "$iid" "$comments_context_value" "$pipeline_context_value"
}

extract_cwd() {
    local input="$1"

    HOOK_INPUT="$input" python3 <<'PY'
import json
import os

try:
    data = json.loads(os.environ.get("HOOK_INPUT") or "{}")
except json.JSONDecodeError:
    data = {}

print(data.get("cwd", ""))
PY
}

resolve_base_ref() {
    local repo_root="$1"
    local candidate=""

    for candidate in origin/develop origin/main origin/master; do
        if git_timeout -C "$repo_root" show-ref --verify --quiet "refs/remotes/$candidate"; then
            printf '%s\n' "$candidate"
            return 0
        fi
    done

    candidate="$(git_timeout -C "$repo_root" symbolic-ref --quiet --short refs/remotes/origin/HEAD)"
    if [[ -n "$candidate" ]] && git_timeout -C "$repo_root" show-ref --verify --quiet "refs/remotes/$candidate"; then
        printf '%s\n' "$candidate"
    fi
}

summarize_repo() {
    local target="$1"
    local include_pipeline="$2"
    local repo_root=""
    local repo_name=""
    local branch=""
    local short_sha=""
    local commit_subject=""
    local state="dirty"
    local untracked_count="0"
    local base_ref=""
    local base_label="none"
    local counts=""
    local ahead="n/a"
    local behind="n/a"
    local merge_request_context=""
    local untracked_phrase=""

    repo_root="$(git_timeout -C "$target" rev-parse --show-toplevel)"
    if [[ -z "$repo_root" ]]; then
        return 1
    fi

    repo_name="$(basename "$repo_root")"
    branch="$(git_timeout -C "$repo_root" symbolic-ref --quiet --short HEAD || printf '%s' 'detached')"
    if [[ -z "$branch" ]]; then
        branch='detached'
    fi
    short_sha="$(git_timeout -C "$repo_root" rev-parse --short HEAD || printf '%s' '?')"
    commit_subject="$(git_timeout -C "$repo_root" log -1 --pretty=%s || printf '%s' 'no commits')"
    commit_subject="$(printf '%s' "$commit_subject" | tr '\n' ' ' | tr '|' '/')"

    if [[ -z "$(git_timeout -C "$repo_root" status --porcelain --untracked-files=normal)" ]]; then
        state="clean"
    fi

    untracked_count="$(git_timeout -C "$repo_root" ls-files --others --exclude-standard 2>/dev/null | wc -l | tr -d '[:space:]')"
    if [[ "$untracked_count" -eq 0 ]]; then
        untracked_phrase='no untracked files'
    elif [[ "$untracked_count" -eq 1 ]]; then
        untracked_phrase='1 untracked file'
    else
        untracked_phrase="$untracked_count untracked files"
    fi

    base_ref="$(resolve_base_ref "$repo_root")"
    if [[ -n "$base_ref" ]]; then
        base_label="$base_ref"
        counts="$(git_timeout -C "$repo_root" rev-list --left-right --count "HEAD...$base_ref")"
        if [[ -n "$counts" ]]; then
            read -r ahead behind <<<"$counts"
        fi
    fi

    printf '%s is on branch %s@%s "%s", is %s vs:%s & +%s/-%s commits and has %s.' \
        "$repo_name" \
        "$branch" \
        "$short_sha" \
        "$commit_subject" \
        "$state" \
        "$base_label" \
        "$ahead" \
        "$behind" \
        "$untracked_phrase"

    merge_request_context="$(mr_context "$repo_root" "$include_pipeline" "$branch")"
    if [[ -n "$merge_request_context" ]]; then
        printf ' %s.' "$merge_request_context"
    fi
    printf '\n'
}

if ! command -v python3 >/dev/null 2>&1; then
    emit_continue
    exit 0
fi

# Read stdin with timeout (use dd for non-blocking read)
hook_input=""
if [[ ! -t 0 ]]; then
    hook_input="$(timeout 0.5 cat 2>/dev/null || true)"
fi
cwd="$(extract_cwd "$hook_input")"

# Fallback to current directory if cwd not provided
if [[ -z "$cwd" ]]; then
    cwd="$(pwd)"
fi

if [[ ! -d "$cwd" ]]; then
    emit_continue
    exit 0
fi

declare -a repo_targets=()
declare -a summaries=()

current_root="$(git_timeout -C "$cwd" rev-parse --show-toplevel)"
if [[ -n "$current_root" ]]; then
    repo_targets=("$current_root")
else
    # Scan child directories with timeout protection
    declare -a child_dirs=()
    while IFS= read -r -d '' child_dir; do
        child_dirs+=("$child_dir")
    done < <(timeout 1 find "$cwd" -mindepth 1 -maxdepth 1 -type d -print0 2>/dev/null)
    
    for child_dir in "${child_dirs[@]}"; do
        repo_root="$(git_timeout -C "$child_dir" rev-parse --show-toplevel)"
        if [[ -n "$repo_root" ]]; then
            repo_targets+=("$repo_root")
        fi
    done
    
    # Remove duplicates
    if (( ${#repo_targets[@]} > 0 )); then
        declare -a unique_repos=()
        declare -A seen=()
        for repo in "${repo_targets[@]}"; do
            if [[ -z "${seen[$repo]:-}" ]]; then
                unique_repos+=("$repo")
                seen[$repo]=1
            fi
        done
        repo_targets=("${unique_repos[@]}")
    fi

    if (( ${#repo_targets[@]} == 0 || ${#repo_targets[@]} > 10 )); then
        emit_continue
        exit 0
    fi
fi

include_pipeline="false"
if (( ${#repo_targets[@]} == 1 )); then
    include_pipeline="true"
fi

summary_dir="$(mktemp -d)"
trap 'rm -rf "$summary_dir"' EXIT

for index in "${!repo_targets[@]}"; do
    summarize_repo "${repo_targets[$index]}" "$include_pipeline" >"$summary_dir/$index" &
done
wait

for index in "${!repo_targets[@]}"; do
    summary="$(<"$summary_dir/$index")"
    if [[ -n "$summary" ]]; then
        summaries+=("$summary")
    fi
done

if (( ${#summaries[@]} == 0 )); then
    emit_continue
    exit 0
fi

joined_summary=""
for summary in "${summaries[@]}"; do
    if [[ -n "$joined_summary" ]]; then
        joined_summary+=$'\n'
    fi
    joined_summary+="$summary"
done

if (( ${#summaries[@]} == 1 )); then
    repository_intro='1 repository detected.'
else
    repository_intro="${#summaries[@]} sub-repositories detected."
fi

emit_context "$repository_intro"$'\n'"$joined_summary"
