#!/usr/bin/env bash
# SessionStart: one line per repository where worktrees matter, silent otherwise.
# Runs the repository's own `make worktree-check` (repository code) only where .worktree.conf opts in.
# Reports only; never creates, starts or removes anything.
set -u

readonly BUDGET_SECONDS=15
readonly MAX_REPOSITORIES=20

emit() {
    if [ -z "$1" ]; then
        printf '%s\n' '{"continue":true}'
        return
    fi
    HOOK_CONTEXT="$1" python3 <<'PY'
import json
import os

# Copilot CLI reads the top-level field; Claude, VS Code Local, and Codex read the nested field.
context = os.environ["HOOK_CONTEXT"]
print(json.dumps({
    "additionalContext": context,
    "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context},
}))
PY
}

command -v python3 >/dev/null 2>&1 && command -v timeout >/dev/null 2>&1 || { printf '%s\n' '{"continue":true}'; exit 0; }

input=""
[ -t 0 ] || input="$(timeout 0.5 cat 2>/dev/null || true)"
cwd="$(HOOK_INPUT="$input" python3 -c '
import json, os
try:
    print(json.loads(os.environ.get("HOOK_INPUT") or "{}").get("cwd", ""))
except (ValueError, AttributeError):
    print("")')"
[ -n "$cwd" ] || cwd="$(pwd)"
[ -d "$cwd" ] || { emit ""; exit 0; }

# The session repository, or repositories up to two levels below a workspace folder.
candidates=()
if git -C "$cwd" rev-parse --git-dir >/dev/null 2>&1; then
    candidates=("$cwd")
else
    while IFS= read -r -d '' dir; do
        candidates+=("$(dirname "$dir")")
    done < <(timeout 2 find "$cwd" -mindepth 2 -maxdepth 3 -name .git -not -path '*/node_modules/*' -print0 2>/dev/null | sort -z)
fi

has_compose() {
    local dir file
    for dir in "$1" "$1"/*/; do
        for file in compose.yaml compose.yml docker-compose.yaml docker-compose.yml; do
            [ -f "${dir%/}/$file" ] && return 0
        done
    done
    return 1
}

declare -A seen=()
lines=""
repositories=0
start="$(date +%s)"
for dir in "${candidates[@]}"; do
    common="$(timeout 1 git -C "$dir" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || continue
    [ -n "${seen[$common]:-}" ] && continue
    seen[$common]=1
    main="$(dirname "$common")"
    repo="$(basename "$main")"
    if [ ! -f "$main/.worktree.conf" ]; then
        # Git-only warning: worktrees created by other tools may share the main clone's Docker resources.
        linked="$(timeout 1 git -C "$main" worktree list --porcelain 2>/dev/null | grep -c '^worktree ' || true)"
        if [ "${linked:-0}" -gt 1 ] && has_compose "$main"; then
            lines+="[worktrees] $repo has $((linked - 1)) linked worktree(s) but no worktree contract: a Docker Compose stack started in one may collide with the main clone. Avoid docker compose there; the worktree-set-up skill adds the contract."$'\n'
        fi
        continue
    fi
    repositories=$((repositories + 1))
    remaining=$((BUDGET_SECONDS - ($(date +%s) - start)))
    if [ "$repositories" -gt "$MAX_REPOSITORIES" ] || [ "$remaining" -le 1 ]; then
        lines+="[worktrees] Repository or time limit reached; run make worktree-check in the remaining repositories if needed."$'\n'
        break
    fi
    if ! out="$(timeout "$remaining" make -C "$main" --silent --no-print-directory worktree-check 2>/dev/null)"; then
        out="$repo: worktree-check target unavailable or too slow; see the repository's worktree instructions."
    fi
    [ -n "$out" ] && lines+="[worktrees] $out"$'\n'
done

emit "${lines%$'\n'}"
