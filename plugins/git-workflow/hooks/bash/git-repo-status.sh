#!/usr/bin/env bash
set -u

# Wrapper for git commands with timeout protection
git_timeout() {
    timeout 1 git "$@" 2>/dev/null || true
}

emit_continue() {
    printf '%s\n' '{"continue":true}'
}

emit_context() {
    local context="$1"

    HOOK_CONTEXT="$context" python3 <<'PY'
import json
import os

print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": os.environ["HOOK_CONTEXT"],
    }
}))
PY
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

    repo_root="$(git_timeout -C "$target" rev-parse --show-toplevel)"
    if [[ -z "$repo_root" ]]; then
        return 1
    fi

    repo_name="$(basename "$repo_root")"
    branch="$(git_timeout -C "$repo_root" symbolic-ref --quiet --short HEAD || printf '%s' 'detached')"
    short_sha="$(git_timeout -C "$repo_root" rev-parse --short HEAD || printf '%s' '?')"
    commit_subject="$(git_timeout -C "$repo_root" log -1 --pretty=%s || printf '%s' 'no commits')"
    commit_subject="$(printf '%s' "$commit_subject" | tr '\n' ' ' | tr '|' '/')"

    if [[ -z "$(git_timeout -C "$repo_root" status --porcelain --untracked-files=normal)" ]]; then
        state="clean"
    fi

    untracked_count="$(git_timeout -C "$repo_root" ls-files --others --exclude-standard 2>/dev/null | wc -l | tr -d '[:space:]')"

    base_ref="$(resolve_base_ref "$repo_root")"
    if [[ -n "$base_ref" ]]; then
        base_label="$base_ref"
        counts="$(git_timeout -C "$repo_root" rev-list --left-right --count "HEAD...$base_ref")"
        if [[ -n "$counts" ]]; then
            read -r ahead behind <<<"$counts"
        fi
    fi

    printf '%s %s@%s "%s" %s vs:%s +%s/-%s untracked:%s\n' \
        "$repo_name" \
        "$branch" \
        "$short_sha" \
        "$commit_subject" \
        "$state" \
        "$base_label" \
        "$ahead" \
        "$behind" \
        "$untracked_count"
}

if ! command -v python3 >/dev/null 2>&1; then
    emit_continue
    exit 0
fi

# Read stdin with timeout (use dd for non-blocking read)
hook_input=""
if [[ -p /dev/stdin ]]; then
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

for repo_root in "${repo_targets[@]}"; do
    summary="$(summarize_repo "$repo_root")"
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
        joined_summary+=" | "
    fi
    joined_summary+="$summary"
done

emit_context "Git: $joined_summary"
