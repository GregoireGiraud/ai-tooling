#!/usr/bin/env bash
# Publish or delete explicitly selected agent implementation draft notes on one MR.
# Usage: manage-drafts.sh <repo-dir> <mr-iid> <publish|delete> <draft-id>...

source "$(dirname "${BASH_SOURCE[0]}")/../../glab/scripts/_lib.sh"

[[ $# -ge 4 ]] || die "usage: manage-drafts.sh <repo-dir> <mr-iid> <publish|delete> <draft-id>..."
repo_dir="$1" iid="$2" action="$3"
shift 3
require_number "MR IID" "$iid"
[[ "$action" == "publish" || "$action" == "delete" ]] || die "action must be publish or delete"
require_glab
resolve_repo "$repo_dir"

declare -A selected_ids=()
for draft_id in "$@"; do
    require_number "draft note ID" "$draft_id"
    [[ -z "${selected_ids[$draft_id]:-}" ]] || die "duplicate draft note ID: $draft_id"
    selected_ids[$draft_id]=1
done

draft_dir="$(mktemp -d)"
trap 'rm -rf "$draft_dir"' EXIT
drafts_file="$draft_dir/drafts.json"
gl_api_to_file "merge_requests/$iid/draft_notes?per_page=100" "$drafts_file" --paginate

# Validate the entire selection before changing any draft.
for draft_id in "$@"; do
    if ! jq -e --arg id "$draft_id" \
        'any(.[]; (.id | tostring) == $id and ((.note // "") | startswith("**[Agent implementation note]**")))' \
        "$drafts_file" >/dev/null; then
        die "draft note $draft_id is missing or is not an agent implementation note"
    fi
done

for draft_id in "$@"; do
    endpoint="merge_requests/$iid/draft_notes/$draft_id"
    if [[ "$action" == "publish" ]]; then
        endpoint="$endpoint/publish"
        method="PUT"
    else
        method="DELETE"
    fi
    if ! gl_api "$endpoint" --method "$method" >"$draft_dir/result.json"; then
        die "$action failed for draft note $draft_id; inspect GitLab before retrying"
    fi
    gl_api_to_file "merge_requests/$iid/draft_notes?per_page=100" "$drafts_file" --paginate
    if jq -e --arg id "$draft_id" 'any(.[]; (.id | tostring) == $id)' "$drafts_file" >/dev/null; then
        die "draft note $draft_id remains pending after $action; inspect GitLab before retrying"
    fi
    printf '%s %s\n' "$action" "$draft_id"
done
