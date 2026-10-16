# shellcheck shell=bash
# Shared helpers for the glab scripts. Source it; do not execute it.

set -euo pipefail

GLAB_MIN_VERSION="1.123.0"

die() {
    printf 'error: %s\n' "$*" >&2
    exit 1
}

require_glab() {
    command -v glab >/dev/null || die "glab is not installed (need >= $GLAB_MIN_VERSION)"
    command -v jq >/dev/null || die "jq is not installed"
    local version
    version="$(glab --version | sed -nE 's/^glab ([0-9]+\.[0-9]+\.[0-9]+).*/\1/p' | head -1)"
    [[ -n "$version" ]] || die "cannot read the glab version"
    if [[ "$(printf '%s\n%s\n' "$GLAB_MIN_VERSION" "$version" | sort -V | head -1)" != "$GLAB_MIN_VERSION" ]]; then
        die "glab $version is too old; these scripts need >= $GLAB_MIN_VERSION"
    fi
}

# Sets REPO_DIR, GITLAB_HOST_NAME, PROJECT_PATH, PROJECT_ID_ENC and REPO_URL from a Git working tree.
resolve_repo() {
    local dir="$1" remote="${2:-origin}" url
    [[ -n "$dir" ]] || die "missing repository directory"
    REPO_DIR="$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null)" || die "$dir is not inside a Git repository"
    url="$(git -C "$REPO_DIR" remote get-url "$remote" 2>/dev/null)" || die "$REPO_DIR has no '$remote' remote"
    case "$url" in
        git@*:*) GITLAB_HOST_NAME="${url#git@}"; GITLAB_HOST_NAME="${GITLAB_HOST_NAME%%:*}"; PROJECT_PATH="${url#*:}" ;;
        ssh://*) url="${url#ssh://}"; url="${url#*@}"; GITLAB_HOST_NAME="${url%%/*}"; GITLAB_HOST_NAME="${GITLAB_HOST_NAME%%:*}"; PROJECT_PATH="${url#*/}" ;;
        http://* | https://*) url="${url#*://}"; url="${url#*@}"; GITLAB_HOST_NAME="${url%%/*}"; PROJECT_PATH="${url#*/}" ;;
        *) die "unsupported remote URL: $url" ;;
    esac
    PROJECT_PATH="${PROJECT_PATH%.git}"
    PROJECT_ID_ENC="$(jq -rn --arg p "$PROJECT_PATH" '$p | @uri')"
    # shellcheck disable=SC2034 # used by the scripts that source this file
    REPO_URL="https://$GITLAB_HOST_NAME/$PROJECT_PATH"
}

# Calls the REST API for the resolved project; extra arguments are passed to glab api.
gl_api() {
    local endpoint="$1"
    shift
    glab api --hostname "$GITLAB_HOST_NAME" "$@" "projects/$PROJECT_ID_ENC/$endpoint"
}

# Calls the API and writes the body to a file; fails with the API message instead of a parse error.
gl_api_to_file() {
    local endpoint="$1" output="$2"
    shift 2
    if ! gl_api "$endpoint" "$@" >"$output" 2>"$output.err"; then
        local message
        message="$(jq -r '.message // .error // empty' "$output" 2>/dev/null || true)"
        [[ -n "$message" ]] || message="$(cat "$output.err")"
        rm -f "$output" "$output.err"
        die "$endpoint failed: $message"
    fi
    rm -f "$output.err"
}

cache_root() {
    printf '%s/glab-snapshots/%s/%s' "${XDG_CACHE_HOME:-$HOME/.cache}" "$GITLAB_HOST_NAME" "$PROJECT_PATH"
}

require_number() {
    [[ "$2" =~ ^[0-9]+$ ]] || die "$1 must be a number, got '$2'"
}
