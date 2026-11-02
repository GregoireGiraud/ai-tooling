#!/usr/bin/env bash
# Git worktrees with private Docker stacks, driven from the main clone of a worktree-ready
# repository (one with a .worktree.conf). See ../SKILL.md for the workflow.
set -uo pipefail

SELF="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"
MARKER='worktree-bootstrapped'
CONF_KEYS=' WT_BASE WT_MAX WT_BRANCH_PATTERN WT_BUSY_PATTERN WT_ACTIVE_MINUTES '

usage() {
    cat <<'EOF'
Usage: worktree.sh [-C <dir>] <command> [arguments]

  advise                     FREE or BUSY verdict for the main clone
  create <branch>            Add a worktree on <branch> and bootstrap it (no container started)
  bootstrap <branch|path>    Re-run the project bootstrap on an existing worktree (repair)
  up <branch|path>           Start the worktree's private stack (tests/QA)
  down <branch|path>         Remove its containers, keep its volumes
  rm <branch|path> [--force] Remove containers, volumes and worktree; keep the branch
  list                       Worktrees with last commit, MR state and prune verdict
  prune [--dry-run]          Remove managed worktrees (and local branches) that are done
  path <branch>              Print the worktree path for <branch>
  check                      One-line summary for session hooks; silent when nothing to say

-C defaults to the current directory: any folder of the repository or of one of its worktrees.
Environment variables override .worktree.conf; WT_HOME (default ~/worktrees) sets where
worktrees are created: $WT_HOME/<repository>/<branch>.
EOF
}

die() { printf 'worktree: %s\n' "$*" >&2; exit 1; }
warn() { printf 'worktree: %s\n' "$*" >&2; }

with_timeout() {
    local seconds="$1"; shift
    if command -v timeout >/dev/null 2>&1; then timeout "$seconds" "$@"; else "$@"; fi
}

repo_dir="."
if [ "${1:-}" = "-C" ]; then
    repo_dir="${2:-}"
    [ -n "$repo_dir" ] || die "-C needs a directory"
    shift 2
fi
cmd="${1:-help}"
[ "$#" -gt 0 ] && shift

case "$cmd" in help | -h | --help) usage; exit 0 ;; esac

common="$(git -C "$repo_dir" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" ||
    die "not a Git repository: $repo_dir"
[ "$(basename "$common")" = ".git" ] || die "unsupported repository layout (bare or separate git dir): $common"
main="$(dirname "$common")"
repo="$(basename "$main")"
conf="$main/.worktree.conf"

declare -A CONF=()
if [ -f "$conf" ]; then
    while IFS= read -r line || [ -n "$line" ]; do
        line="${line#"${line%%[![:space:]]*}"}"
        case "$line" in '' | '#'*) continue ;; esac
        key="${line%%=*}"
        value="${line#*=}"
        key="${key%"${key##*[![:space:]]}"}"
        value="${value#"${value%%[![:space:]]*}"}"
        value="${value%"${value##*[![:space:]]}"}"
        case "$value" in \"*\" | \'*\') value="${value:1:${#value}-2}" ;; esac
        case "$CONF_KEYS" in *" $key "*) CONF[$key]="$value" ;; *) warn "ignoring unknown key in $conf: $key" ;; esac
    done <"$conf"
fi

# Environment first, then .worktree.conf, then the default.
setting() {
    local value
    value="$(printenv "$1")" && [ -n "$value" ] && { printf '%s' "$value"; return; }
    value="${CONF[$1]:-}"
    [ -n "$value" ] && { printf '%s' "$value"; return; }
    printf '%s' "$2"
}

WT_HOME="$(setting WT_HOME "$HOME/worktrees")"
# Git records resolved paths: resolve symlinks so "managed" comparisons hold.
[ -d "$WT_HOME" ] && WT_HOME="$(cd "$WT_HOME" && pwd -P)"
root="$WT_HOME/$repo"
max="$(setting WT_MAX 3)"
branch_pattern="$(setting WT_BRANCH_PATTERN '^[a-z0-9][a-z0-9._/-]*$')"
busy_pattern="$(setting WT_BUSY_PATTERN '(^|[ /])(phpunit|behat|phpstan|pest|psalm|vitest|jest|mocha|pytest|eslint|prettier|tsc|vue-tsc|playwright|cypress)( |$)')"
active_minutes="$(setting WT_ACTIVE_MINUTES 30)"
glab_timeout="$(setting WT_GLAB_TIMEOUT 3)"

base_ref() {
    local base
    base="$(setting WT_BASE '')"
    [ -z "$base" ] && base="$(git -C "$main" symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null)"
    printf '%s' "$base"
}

slug() { printf '%s' "${1//\//-}"; }

compose_project() {
    printf '%s-wt-%s' "$repo" "$(slug "$1")" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9_-' '-'
}

# Linked worktrees (the main one excluded): "<path>\t<branch>" per line.
linked() {
    git -C "$main" worktree list --porcelain | awk '
        function flush() { if (n > 1 && p != "") print p "\t" b; p = ""; b = "" }
        /^worktree / { n++; p = substr($0, 10); b = "(detached)"; next }
        /^branch / { b = substr($0, 8); sub("^refs/heads/", "", b); next }
        /^$/ { flush() }
        END { flush() }'
}

linked_count() { linked | grep -c . || true; }

managed() { case "$1" in "$root"/*) return 0 ;; *) return 1 ;; esac; }

marker_path() {
    local gitdir
    gitdir="$(git -C "$1" rev-parse --absolute-git-dir 2>/dev/null)" || return 1
    printf '%s/%s' "$gitdir" "$MARKER"
}

bootstrapped() {
    local marker
    marker="$(marker_path "$1")" && [ -f "$marker" ]
}

# Resolve "<path>\t<branch>" from a branch name or a worktree path.
resolve() {
    local target="$1" path branch
    while IFS=$'\t' read -r path branch; do
        if [ "$branch" = "$target" ] || [ "$path" = "$target" ] || [ "$path" = "${target%/}" ]; then
            printf '%s\t%s' "$path" "$branch"
            return 0
        fi
    done < <(linked)
    return 1
}

require_ready() {
    [ -f "$conf" ] || die "$repo is not worktree-ready (no .worktree.conf). Use the worktree-set-up skill first."
}

require_target() {
    [ -n "${1:-}" ] || die "$cmd needs a branch or a worktree path"
    local found
    found="$(resolve "$1")" || die "no worktree for '$1' in $repo. Run: worktree.sh list"
    target_path="${found%%$'\t'*}"
    target_branch="${found#*$'\t'}"
    [ -d "$target_path" ] || die "worktree folder is missing: $target_path (git worktree prune cleans the record)"
}

project_make() {
    local target="$1" path="$2" branch="$3"
    make -C "$main" --no-print-directory "$target" \
        WT_DEST="$path" WT_PROJECT="$(compose_project "$branch")" WT_BRANCH="$branch"
}

do_bootstrap() {
    local path="$1" branch="$2" marker
    project_make worktree-bootstrap "$path" "$branch" || die "worktree-bootstrap failed for $path. Fix it, then run: worktree.sh bootstrap $branch"
    marker="$(marker_path "$path")" && touch "$marker"
}

cmd_create() {
    local branch="${1:-}" path base count
    require_ready
    [ -n "$branch" ] || die "create needs a branch name"
    [[ "$branch" =~ $branch_pattern ]] || die "branch '$branch' does not match WT_BRANCH_PATTERN ($branch_pattern)"
    path="$root/$(slug "$branch")"
    [ ! -e "$path" ] || die "already exists: $path. To repair it: worktree.sh bootstrap $branch"
    count="$(linked_count)"
    [ "$count" -lt "$max" ] || die "$count worktree(s) already exist (WT_MAX=$max). Run worktree.sh list, then ask the user to prune or remove one."
    if git -C "$main" remote get-url origin >/dev/null 2>&1; then
        with_timeout 30 git -C "$main" fetch --quiet origin || warn "git fetch failed, using local refs (the base may be stale)."
    fi
    mkdir -p "$root"
    if git -C "$main" show-ref --verify --quiet "refs/heads/$branch"; then
        git -C "$main" worktree add "$path" "$branch" || exit 1
    elif git -C "$main" show-ref --verify --quiet "refs/remotes/origin/$branch"; then
        git -C "$main" worktree add --track -b "$branch" "$path" "origin/$branch" || exit 1
    else
        base="$(base_ref)"
        [ -n "$base" ] || die "no base branch: set WT_BASE in $conf"
        git -C "$main" worktree add --no-track -b "$branch" "$path" "$base" || exit 1
    fi
    do_bootstrap "$path" "$branch"
    printf '\nWorktree ready on branch %s: %s\n' "$branch" "$path"
    printf 'Work there with absolute paths. To run tests or QA: %s -C %s up %s\n' "$SELF" "$main" "$branch"
}

cmd_bootstrap() {
    require_ready
    require_target "${1:-}"
    do_bootstrap "$target_path" "$target_branch"
    printf 'Bootstrapped: %s\n' "$target_path"
}

cmd_up() {
    require_ready
    require_target "${1:-}"
    bootstrapped "$target_path" || die "$target_path is not bootstrapped, so its stack is not isolated. Run: worktree.sh bootstrap $target_branch"
    project_make worktree-up "$target_path" "$target_branch"
}

cmd_down() {
    require_ready
    require_target "${1:-}"
    bootstrapped "$target_path" || die "$target_path is not bootstrapped: nothing of its own to stop."
    project_make worktree-down "$target_path" "$target_branch"
}

remove_worktree() {
    local path="$1" branch="$2" force="$3"
    # Without the bootstrap, a Compose command in the worktree may target the main clone's project.
    if [ -f "$conf" ] && bootstrapped "$path"; then
        project_make worktree-rm "$path" "$branch" || return 1
    fi
    if [ -n "$force" ]; then git -C "$main" worktree remove --force "$path"; else git -C "$main" worktree remove "$path"; fi
}

cmd_rm() {
    local force=""
    [ "${2:-}" = "--force" ] && force=1
    [ "${1:-}" = "--force" ] && { force=1; set -- "${2:-}"; }
    require_target "${1:-}"
    if [ -z "$force" ] && [ -n "$(git -C "$target_path" status --porcelain)" ]; then
        die "$target_path has uncommitted changes. Commit them, or pass --force to discard them."
    fi
    remove_worktree "$target_path" "$target_branch" "$force" || exit 1
    printf 'Removed %s (branch %s kept)\n' "$target_path" "$target_branch"
}

# "<state> <sha>" of the latest MR whose source branch is $1; state: opened|merged|closed|none|unknown.
mr_info() {
    local json encoded
    command -v glab >/dev/null 2>&1 && command -v python3 >/dev/null 2>&1 || { echo "unknown -"; return; }
    git -C "$main" remote get-url origin >/dev/null 2>&1 || { echo "unknown -"; return; }
    encoded="$(printf '%s' "$1" | python3 -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.stdin.read(), safe=""))')"
    json="$(cd "$main" && with_timeout "$glab_timeout" glab api "projects/:id/merge_requests?source_branch=$encoded&order_by=updated_at&sort=desc&per_page=1" 2>/dev/null)" || { echo "unknown -"; return; }
    printf '%s' "$json" | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except ValueError:
    print("unknown -"); sys.exit()
if isinstance(data, list) and data:
    print(data[0].get("state", "unknown"), data[0].get("sha") or "-")
elif isinstance(data, list):
    print("none -")
else:
    print("unknown -")'
}

# Git-only fallback: the remote branch was deleted and HEAD is merged into the base.
git_done() {
    local path="$1" branch="$2" remote merge base
    remote="$(git -C "$main" config "branch.$branch.remote" 2>/dev/null)" || { echo "no MR, never pushed"; return 1; }
    merge="$(git -C "$main" config "branch.$branch.merge" 2>/dev/null)"
    if git -C "$main" show-ref --verify --quiet "refs/remotes/$remote/${merge#refs/heads/}"; then
        echo "no MR, branch still on $remote"; return 1
    fi
    base="$(base_ref)"
    if [ -n "$base" ] && git -C "$main" merge-base --is-ancestor "$(git -C "$path" rev-parse HEAD)" "$base" 2>/dev/null; then
        return 0
    fi
    echo "remote branch deleted but not merged into ${base:-the base}: check it manually"
    return 1
}

# Rows "<verdict>\t<branch>\t<path>\t<state>\t<detail>"; verdict is PRUNABLE or keep.
evaluate() {
    local path branch state sha head reason
    while IFS=$'\t' read -r path branch; do
        if [ ! -d "$path" ]; then
            printf 'keep\t%s\t%s\t-\tfolder missing (git worktree prune cleans the record)\n' "$branch" "$path"
            continue
        fi
        read -r state sha < <(mr_info "$branch")
        head="$(git -C "$path" rev-parse HEAD 2>/dev/null)"
        reason=""
        if ! managed "$path"; then reason="created outside $root, not managed"
        elif [ "$branch" = "(detached)" ]; then reason="detached HEAD"
        elif [ -n "$(git -C "$path" status --porcelain)" ]; then reason="uncommitted changes"
        elif [ "$state" = "opened" ]; then reason="MR open"
        elif [ "$state" = "merged" ] || [ "$state" = "closed" ]; then
            [ "$head" = "$sha" ] || reason="commits not in the MR"
        else
            reason="$(git_done "$path" "$branch")" || true
        fi
        if [ -z "$reason" ]; then
            printf 'PRUNABLE\t%s\t%s\t%s\t\n' "$branch" "$path" "$state"
        else
            printf 'keep\t%s\t%s\t%s\t%s\n' "$branch" "$path" "$state" "$reason"
        fi
    done < <(linked)
}

cmd_list() {
    local verdict branch path state detail when flag rows=0
    while IFS=$'\t' read -r verdict branch path state detail; do
        rows=$((rows + 1))
        when="$(git -C "$path" log -1 --format=%cr 2>/dev/null || echo '-')"
        flag=""
        [ -d "$path" ] && [ -f "$conf" ] && ! bootstrapped "$path" && flag=" [not bootstrapped]"
        printf '%-30s %-16s %-8s %s%s\n    %s\n' "$branch" "$when" "$state" \
            "$([ "$verdict" = PRUNABLE ] && echo PRUNABLE || echo "keep: $detail")" "$flag" "$path"
    done < <(evaluate)
    [ "$rows" -gt 0 ] || echo "No worktree."
}

cmd_prune() {
    local dry="" verdict branch path state detail
    [ "${1:-}" = "--dry-run" ] && dry=1
    [ -n "${DRY_RUN:-}" ] && dry=1
    if git -C "$main" remote get-url origin >/dev/null 2>&1; then
        with_timeout 30 git -C "$main" fetch --quiet --prune origin || warn "git fetch failed: remote state may be stale."
    fi
    git -C "$main" worktree prune
    while IFS=$'\t' read -r verdict branch path state detail; do
        if [ "$verdict" != PRUNABLE ]; then
            printf 'keep      %s (%s)\n' "$branch" "$detail"
        elif [ -n "$dry" ]; then
            printf 'would rm  %s (%s)\n' "$branch" "$path"
        else
            remove_worktree "$path" "$branch" "" && git -C "$main" branch -D "$branch" >/dev/null &&
                printf 'removed   %s (%s)\n' "$branch" "$path"
        fi
    done < <(evaluate)
}

cmd_advise() {
    local branch base base_branch dirty ts idle running=0 count reasons=() ids id dir
    branch="$(git -C "$main" branch --show-current)"
    base="$(base_ref)"
    base_branch="${base#*/}"
    dirty="$(git --no-optional-locks -C "$main" status --porcelain | grep -c . || true)"
    [ "$dirty" -gt 0 ] && reasons+=("$dirty uncommitted file(s)")
    # Commits, checkouts and rebases count off the base branch; a pull on the base is not work.
    ts="$(git -C "$main" log -g -1 --date=unix --format=%gd HEAD 2>/dev/null | tr -cd '0-9')"
    if [ -n "$ts" ] && [ "$branch" != "$base_branch" ]; then
        idle=$((($(date +%s) - ts) / 60))
        [ "$idle" -lt "$active_minutes" ] && reasons+=("HEAD moved $idle min ago")
    fi
    if command -v docker >/dev/null 2>&1; then
        ids="$(with_timeout 5 docker ps --format '{{.ID}} {{.Label "com.docker.compose.project.working_dir"}}' 2>/dev/null || true)"
        while read -r id dir; do
            case "$dir" in "$main" | "$main"/*) ;; *) continue ;; esac
            if with_timeout 5 docker top "$id" -o pid,args 2>/dev/null | grep -Eq "$busy_pattern"; then running=$((running + 1)); fi
        done <<<"$ids"
    fi
    [ "$running" -gt 0 ] && reasons+=("tests or QA running in $running container(s)")
    count="$(linked_count)"
    if [ "${#reasons[@]}" -gt 0 ]; then
        printf 'Main clone BUSY on branch %s (%s). Unless your task IS that work, leave the main clone untouched and run: %s -C %s create <branch> (%s/%s worktrees used).\n' \
            "$branch" "$(IFS=';'; echo "${reasons[*]}" | sed 's/;/, /g')" "$SELF" "$main" "$count" "$max"
    else
        printf 'Main clone FREE (branch %s, clean, idle). Work in the main clone; no worktree needed (%s/%s worktrees used).\n' \
            "$branch" "$count" "$max"
    fi
}

has_compose() {
    local dir
    for dir in "$main" "$main"/*/; do
        for file in compose.yaml compose.yml docker-compose.yaml docker-compose.yml; do
            [ -f "${dir%/}/$file" ] && return 0
        done
    done
    return 1
}

cmd_check() {
    local verdict branch path state detail items=() prunable=0 unbooted=() count=0 msg
    if [ ! -f "$conf" ]; then
        count="$(linked_count)"
        if [ "$count" -gt 0 ] && has_compose; then
            printf '%s has %s linked worktree(s) but is not worktree-ready: a Docker Compose stack started in one can collide with the main clone. Avoid docker compose there; the worktree-set-up skill makes the repository ready.\n' "$repo" "$count"
        fi
        return 0
    fi
    while IFS=$'\t' read -r verdict branch path state detail; do
        count=$((count + 1))
        if [ "$verdict" = PRUNABLE ]; then items+=("$branch ($state, PRUNABLE)"); prunable=$((prunable + 1))
        else items+=("$branch ($detail)"); fi
        [ -d "$path" ] && ! bootstrapped "$path" && unbooted+=("$branch")
    done < <(evaluate)
    msg="$repo is worktree-ready ($count/$max worktrees"
    [ "$count" -gt 0 ] && msg+=": $(printf '%s; ' "${items[@]}" | sed 's/; $//')"
    msg+="). Before your first edit in $repo, load the worktree skill and run: $SELF -C $main advise."
    [ "$prunable" -gt 0 ] && msg+=" Prunable worktrees: tell the user, who runs: $SELF -C $main prune."
    [ "${#unbooted[@]}" -gt 0 ] && msg+=" Not bootstrapped (Docker not isolated): ${unbooted[*]}; run: $SELF -C $main bootstrap <branch> before using Docker there."
    printf '%s\n' "$msg"
}

case "$cmd" in
    advise) cmd_advise ;;
    create) cmd_create "$@" ;;
    bootstrap) cmd_bootstrap "$@" ;;
    up) cmd_up "$@" ;;
    down) cmd_down "$@" ;;
    rm) cmd_rm "$@" ;;
    list) cmd_list ;;
    prune) cmd_prune "$@" ;;
    path) [ -n "${1:-}" ] || die "path needs a branch"
          resolve "$1" | cut -f1 | grep . || printf '%s/%s\n' "$root" "$(slug "$1")" ;;
    check) cmd_check ;;
    *) usage >&2; exit 2 ;;
esac
