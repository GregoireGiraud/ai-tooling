#!/usr/bin/env bash
# Create a GitLab merge request non-interactively, or report the one that already exists.
#
# Usage: mr-create.sh <repo-dir> <target-branch> <title> <description-file> [--draft] [--source <branch>] [--dry-run]

source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

[[ $# -ge 4 ]] || die "usage: mr-create.sh <repo-dir> <target-branch> <title> <description-file> [--draft] [--source <branch>] [--dry-run]"
repo_dir="$1" target="$2" title="$3" description_file="$4"
shift 4
draft=() source_branch="" dry_run=false
while [[ $# -gt 0 ]]; do
    case "$1" in
        --draft) draft=(--draft) ;;
        --source) source_branch="${2:?--source needs a branch}"; shift ;;
        --dry-run) dry_run=true ;;
        *) die "unknown option: $1" ;;
    esac
    shift
done

require_glab
resolve_repo "$repo_dir"
[[ -s "$description_file" ]] || die "description file is missing or empty: $description_file"
[[ -n "$title" ]] || die "title is empty"

if [[ -z "$source_branch" ]]; then
    source_branch="$(git -C "$REPO_DIR" symbolic-ref --quiet --short HEAD)" || die "detached HEAD; pass --source <branch>"
fi
[[ "$source_branch" != "$target" ]] || die "source and target are both '$target'"

branch_enc="$(jq -rn --arg b "$source_branch" '$b | @uri')"
branch_json="$(gl_api "repository/branches/$branch_enc")" ||
    die "cannot inspect branch '$source_branch' on GitLab; check authentication and network access"
remote_sha="$(jq -r '.commit.id // empty' <<<"$branch_json")" ||
    die "invalid branch response for '$source_branch'"
[[ -n "$remote_sha" ]] || die "branch '$source_branch' is not on GitLab; run: git -C $REPO_DIR push -u origin $source_branch"
local_sha="$(git -C "$REPO_DIR" rev-parse --verify --quiet "refs/heads/$source_branch" || true)"
if [[ -n "$local_sha" && "$local_sha" != "$remote_sha" ]]; then
    die "local '$source_branch' ($local_sha) differs from GitLab ($remote_sha); push first"
fi

existing="$(gl_api "merge_requests?state=opened&source_branch=$branch_enc" | jq -c 'first // empty | {iid, web_url, title, target_branch}')"
if [[ -n "$existing" ]]; then
    printf 'MR already open for %s:\n%s\n' "$source_branch" "$existing"
    exit 0
fi

command=(glab mr create --repo "$REPO_URL" --source-branch "$source_branch" --target-branch "$target"
    --title "$title" --description-file "$description_file" --yes "${draft[@]}")
if $dry_run; then
    printf '%q ' "${command[@]}"
    printf '\n'
    exit 0
fi
"${command[@]}" >/dev/null

gl_api "merge_requests?state=opened&source_branch=$branch_enc" |
    jq -e -c 'first | {iid, web_url, title, source_branch, target_branch, draft}' ||
    die "glab reported success but no open MR was found for $source_branch"
