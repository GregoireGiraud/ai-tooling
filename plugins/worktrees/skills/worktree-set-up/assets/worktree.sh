#!/usr/bin/env bash
# Repository-local implementation behind the public worktree-* Make targets.
# Copy this file with worktree.mk; it has no dependency on an installed plugin.
set -uo pipefail

MARKER='worktree-bootstrapped'
CONF_KEYS=' WT_BASE WT_MAX WT_BRANCH_PATTERN WT_ACTIVE_MINUTES WT_GLAB_TIMEOUT '

usage() {
    echo "Utiliser make worktree-{check,advise,create,bootstrap,up,down,rm,list,prune,path}."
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
    [ -n "$repo_dir" ] || die "-C demande un dossier"
    shift 2
fi
cmd="${1:-help}"
[ "$#" -gt 0 ] && shift

case "$cmd" in help | -h | --help) usage; exit 0 ;; esac

common="$(git -C "$repo_dir" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" ||
    die "Hors dépôt Git : $repo_dir"
[ "$(basename "$common")" = ".git" ] || die "Disposition Git non prise en charge : $common"
main="$(dirname "$common")"
repo="$(basename "$main")"
conf="$main/.worktree.conf"
printf -v make_command 'make -C %q' "$main"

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
        case "$CONF_KEYS" in *" $key "*) CONF[$key]="$value" ;; *) warn "Clé inconnue ignorée dans $conf: $key" ;; esac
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
active_minutes="$(setting WT_ACTIVE_MINUTES 30)"
glab_timeout="$(setting WT_GLAB_TIMEOUT 3)"

base_ref() {
    local base
    base="$(setting WT_BASE '')"
    [ -z "$base" ] && base="$(git -C "$main" symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null)"
    printf '%s' "$base"
}

slug() { printf '%s' "${1//\//-}"; }

digest() {
    python3 -c 'import hashlib, sys; print(hashlib.sha256(sys.argv[1].encode()).hexdigest()[:12])' "$1"
}

environment_id() {
    local gitdir prefix
    gitdir="$(git -C "$1" rev-parse --absolute-git-dir)" || return 1
    prefix="$(printf '%s' "$repo" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9_-' '-' | cut -c1-24)"
    printf 'wt-%s-%s' "$prefix" "$(digest "$gitdir")"
}

branch_path() { printf '%s/%s-%s' "$root" "$(slug "$1")" "$(digest "$1")"; }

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
    marker="$(marker_path "$1")" && [ -f "$marker" ] && [ "$(cat "$marker")" = "$(environment_id "$1")" ]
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
    [ -f "$conf" ] || die "$repo : contrat absent (.worktree.conf). Suivre les instructions du dépôt pour le préparer."
}

require_target() {
    [ -n "${1:-}" ] || die "$cmd demande une branche ou un chemin de worktree"
    local found
    found="$(resolve "$1")" || die "Aucun worktree pour '$1' dans $repo. Utiliser : $make_command worktree-list"
    target_path="${found%%$'\t'*}"
    target_branch="${found#*$'\t'}"
    [ -d "$target_path" ] || die "Dossier absent : $target_path (git worktree prune nettoie son inscription)"
}

project_make() {
    local target="$1" path="$2" branch="$3"
    make -C "$main" --silent --no-print-directory "$target" \
        WT_DEST="$path" WT_ID="$(environment_id "$path")" WT_BRANCH="$branch"
}

do_bootstrap() {
    local path="$1" branch="$2" marker
    marker="$(marker_path "$path")" || die "Métadonnées Git introuvables pour $path"
    rm -f "$marker" || die "Impossible d'invalider la préparation : $path"
    project_make worktree-env-bootstrap "$path" "$branch" || die "Préparation échouée : $path. Relancer $make_command worktree-bootstrap WT_BRANCH=$branch"
    environment_id "$path" >"$marker" || die "Impossible d'enregistrer la préparation : $path"
}

cmd_create() {
    local branch="${1:-}" path base count
    require_ready
    [ -n "$branch" ] || die "worktree-create demande WT_BRANCH=<branche>"
    [[ "$branch" =~ $branch_pattern ]] || die "la branche '$branch' ne respecte pas WT_BRANCH_PATTERN ($branch_pattern)"
    path="$(branch_path "$branch")"
    [ ! -e "$path" ] || die "Dossier déjà présent : $path. Réparation : $make_command worktree-bootstrap WT_BRANCH=$branch"
    count="$(linked_count)"
    [ "$count" -lt "$max" ] || die "$count worktrees existent (WT_MAX=$max). Consulter $make_command worktree-list avant un retrait demandé par l’utilisateur."
    if git -C "$main" remote get-url origin >/dev/null 2>&1; then
        with_timeout 30 git -C "$main" fetch --quiet origin || warn "Récupération distante échouée ; références locales utilisées, potentiellement anciennes."
    fi
    mkdir -p "$root"
    if git -C "$main" show-ref --verify --quiet "refs/heads/$branch"; then
        git -C "$main" worktree add "$path" "$branch" || exit 1
    elif git -C "$main" show-ref --verify --quiet "refs/remotes/origin/$branch"; then
        git -C "$main" worktree add --track -b "$branch" "$path" "origin/$branch" || exit 1
    else
        base="$(base_ref)"
        [ -n "$base" ] || die "Branche de base absente : définir WT_BASE dans $conf"
        git -C "$main" worktree add --no-track -b "$branch" "$path" "$base" || exit 1
    fi
    do_bootstrap "$path" "$branch"
    printf '\nWorktree prêt sur la branche %s: %s\n' "$branch" "$path"
    printf 'Démarrer son environnement : %s worktree-up WT_BRANCH=%s\n' "$make_command" "$branch"
}

cmd_bootstrap() {
    require_ready
    require_target "${1:-}"
    do_bootstrap "$target_path" "$target_branch"
    printf 'Préparé : %s\n' "$target_path"
}

cmd_up() {
    require_ready
    require_target "${1:-}"
    bootstrapped "$target_path" || die "$target_path : préparation absente ou invalide. Utiliser $make_command worktree-bootstrap WT_BRANCH=$target_branch"
    project_make worktree-env-up "$target_path" "$target_branch"
}

cmd_down() {
    require_ready
    require_target "${1:-}"
    bootstrapped "$target_path" || die "$target_path : préparation absente ou invalide ; arrêt refusé."
    project_make worktree-env-down "$target_path" "$target_branch"
}

remove_worktree() {
    local path="$1" branch="$2" force="$3"
    # An environment recipe is safe only after successful bootstrap.
    [ ! -f "$(git -C "$path" rev-parse --absolute-git-dir)/locked" ] || { warn "Worktree verrouillé : $path"; return 1; }
    if [ -f "$conf" ] && bootstrapped "$path"; then
        project_make worktree-env-rm "$path" "$branch" || return 1
    fi
    if [ -n "$force" ]; then git -C "$main" worktree remove --force "$path"; else git -C "$main" worktree remove "$path"; fi
}

cmd_rm() {
    local force=""
    [ "${2:-}" = "--force" ] && force=1
    [ "${1:-}" = "--force" ] && { force=1; set -- "${2:-}"; }
    require_target "${1:-}"
    if [ -z "$force" ] && [ -n "$(git -C "$target_path" status --porcelain)" ]; then
        die "$target_path contient des changements non commités. Les committer, ou demander explicitement FORCE=1 pour les supprimer."
    fi
    remove_worktree "$target_path" "$target_branch" "$force" || exit 1
    printf 'Worktree retiré : %s ; branche %s conservée\n' "$target_path" "$target_branch"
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
    remote="$(git -C "$main" config "branch.$branch.remote" 2>/dev/null)" || { echo "sans MR, jamais poussée"; return 1; }
    merge="$(git -C "$main" config "branch.$branch.merge" 2>/dev/null)"
    if git -C "$main" show-ref --verify --quiet "refs/remotes/$remote/${merge#refs/heads/}"; then
        echo "sans MR, branche encore sur $remote"; return 1
    fi
    base="$(base_ref)"
    if [ -n "$base" ] && git -C "$main" merge-base --is-ancestor "$(git -C "$path" rev-parse HEAD)" "$base" 2>/dev/null; then
        return 0
    fi
    echo "branche distante supprimée mais non intégrée dans ${base:-the base}: vérification manuelle nécessaire"
    return 1
}

# Rows "<verdict>\t<branch>\t<path>\t<state>\t<detail>"; verdict is PRUNABLE or keep.
evaluate() {
    local path branch state sha head reason
    while IFS=$'\t' read -r path branch; do
        if [ ! -d "$path" ]; then
            printf 'keep\t%s\t%s\t-\tdossier absent (inscription Git à nettoyer)\n' "$branch" "$path"
            continue
        fi
        read -r state sha < <(mr_info "$branch")
        head="$(git -C "$path" rev-parse HEAD 2>/dev/null)"
        reason=""
        if ! managed "$path"; then reason="créé hors de $root, non géré"
        elif [ "$branch" = "(detached)" ]; then reason="HEAD détaché"
        elif [ -n "$(git --no-optional-locks -C "$path" status --porcelain)" ]; then reason="changements non commités"
        elif [ "$state" = "opened" ]; then reason="MR ouverte"
        elif [ "$state" = "merged" ] || [ "$state" = "closed" ]; then
            [ "$head" = "$sha" ] || reason="commits absents de la MR"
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
        [ -d "$path" ] && [ -f "$conf" ] && ! bootstrapped "$path" && flag=" [non préparé]"
        printf '%-30s %-16s %-8s %s%s\n    %s\n' "$branch" "$when" "$state" \
            "$([ "$verdict" = PRUNABLE ] && echo PRUNABLE || echo "conserver : $detail")" "$flag" "$path"
    done < <(evaluate)
    [ "$rows" -gt 0 ] || echo "Aucun worktree."
}

cmd_prune() {
    local dry="" verdict branch path state detail
    [ "${1:-}" = "--dry-run" ] && dry=1
    [ "${DRY_RUN:-0}" = 1 ] && dry=1
    if [ -z "$dry" ] && git -C "$main" remote get-url origin >/dev/null 2>&1; then
        with_timeout 30 git -C "$main" fetch --quiet --prune origin || die "Récupération distante échouée ; aucun nettoyage."
    fi
    [ -n "$dry" ] || git -C "$main" worktree prune
    while IFS=$'\t' read -r verdict branch path state detail; do
        if [ "$verdict" != PRUNABLE ]; then
            printf 'conserver %s (%s)\n' "$branch" "$detail"
        elif [ -n "$dry" ]; then
            printf 'retirerait %s (%s)\n' "$branch" "$path"
        else
            remove_worktree "$path" "$branch" "" && git -C "$main" branch -D "$branch" >/dev/null &&
                printf 'retiré    %s (%s)\n' "$branch" "$path"
        fi
    done < <(evaluate)
}

cmd_advise() {
    local branch base base_branch dirty ts idle activity count reasons=()
    branch="$(git -C "$main" branch --show-current)"
    base="$(base_ref)"
    base_branch="${base#*/}"
    dirty="$(git --no-optional-locks -C "$main" status --porcelain | grep -c . || true)"
    [ "$dirty" -gt 0 ] && reasons+=("$dirty fichier(s) non commités")
    # Commits, checkouts and rebases count off the base branch; a pull on the base is not work.
    ts="$(git -C "$main" log -g -1 --date=unix --format=%gd HEAD 2>/dev/null | tr -cd '0-9')"
    if [ -n "$ts" ] && [ "$branch" != "$base_branch" ]; then
        idle=$((($(date +%s) - ts) / 60))
        [ "$idle" -lt "$active_minutes" ] && reasons+=("HEAD modifié il y a $idle min")
    fi
    activity="$(make -C "$main" --silent --no-print-directory worktree-env-busy)" || die "Impossible de lire l'activité de l'environnement"
    [ -n "$activity" ] && reasons+=("$activity")
    count="$(linked_count)"
    if [ "${#reasons[@]}" -gt 0 ]; then
        printf 'BUSY : checkout principal sur %s (%s). Sauf si ce travail est le vôtre, utiliser %s worktree-create WT_BRANCH=<branche> (%s/%s worktrees).\n' \
            "$branch" "$(IFS=';'; echo "${reasons[*]}" | sed 's/;/, /g')" "$make_command" "$count" "$max"
    else
        printf 'FREE : checkout principal sur %s, propre et inactif ; travailler ici (%s/%s worktrees).\n' \
            "$branch" "$count" "$max"
    fi
}


cmd_check() {
    local verdict branch path state detail items=() prunable=0 unbooted=() count=0 msg
    [ -f "$conf" ] || return 0
    while IFS=$'\t' read -r verdict branch path state detail; do
        count=$((count + 1))
        if [ "$verdict" = PRUNABLE ]; then items+=("$branch ($state, PRUNABLE)"); prunable=$((prunable + 1))
        else items+=("$branch ($detail)"); fi
        [ -d "$path" ] && ! bootstrapped "$path" && unbooted+=("$branch")
    done < <(evaluate)
    msg="$repo : contrat Make disponible ($count/$max worktrees"
    [ "$count" -gt 0 ] && msg+=": $(printf '%s; ' "${items[@]}" | sed 's/; $//')"
    msg+="). Avant la première modification : $make_command worktree-advise."
    [ "$prunable" -gt 0 ] && msg+=" Worktrees supprimables : $make_command worktree-prune DRY_RUN=1 ; nettoyage sur demande de l’utilisateur."
    [ "${#unbooted[@]}" -gt 0 ] && msg+=" Non préparés : ${unbooted[*]}. Utiliser $make_command worktree-bootstrap WT_BRANCH=<branche> avant de démarrer leur environnement."
    printf '%s\n' "$msg"
}

target="${WT_PATH:-${WT_BRANCH:-}}"
case "$cmd" in
    advise) cmd_advise ;;
    create) cmd_create "${WT_BRANCH:-}" ;;
    bootstrap) cmd_bootstrap "$target" ;;
    up) cmd_up "$target" ;;
    down) cmd_down "$target" ;;
    rm) cmd_rm "$target" "$([ "${FORCE:-0}" = 1 ] && echo --force)" ;;
    list) cmd_list ;;
    prune) cmd_prune "$([ "${DRY_RUN:-0}" = 1 ] && echo --dry-run)" ;;
    path) [ -n "${WT_BRANCH:-}" ] || die "worktree-path demande WT_BRANCH=<branche>"
          resolve "$WT_BRANCH" | cut -f1 | grep . || { branch_path "$WT_BRANCH"; echo; } ;;
    check) cmd_check ;;
    *) usage >&2; exit 2 ;;
esac
