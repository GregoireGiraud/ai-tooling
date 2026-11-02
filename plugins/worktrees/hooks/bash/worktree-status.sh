#!/usr/bin/env bash
# SessionStart: one line per repository where worktrees matter, silent otherwise.
# Reports only; never creates, starts or removes anything.
set -u

readonly BUDGET_SECONDS=15
script="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../skills/worktree/scripts" && pwd)/worktree.sh"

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

command -v python3 >/dev/null 2>&1 || { printf '%s\n' '{"continue":true}'; exit 0; }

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

# The session repository, or the repositories directly under a workspace folder.
candidates=()
if git -C "$cwd" rev-parse --git-dir >/dev/null 2>&1; then
    candidates=("$cwd")
else
    while IFS= read -r -d '' dir; do
        [ -e "$dir/.git" ] && candidates+=("$dir")
    done < <(timeout 1 find "$cwd" -mindepth 1 -maxdepth 1 -type d -print0 2>/dev/null | sort -z)
fi

declare -A seen=()
lines=""
start="$(date +%s)"
for dir in "${candidates[@]}"; do
    common="$(timeout 1 git -C "$dir" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || continue
    [ -n "${seen[$common]:-}" ] && continue
    seen[$common]=1
    remaining=$((BUDGET_SECONDS - ($(date +%s) - start)))
    if [ "$remaining" -le 1 ]; then
        lines+="[worktrees] Time budget reached: run worktree.sh check in the remaining repositories if needed."$'\n'
        break
    fi
    out="$(timeout "$remaining" bash "$script" -C "$dir" check 2>/dev/null)"
    [ -n "$out" ] && lines+="[worktrees] $out"$'\n'
done

emit "${lines%$'\n'}"
