#!/usr/bin/env bash
# Snapshot one merge request (metadata, discussions, head pipeline jobs) into a local cache.
# Reuses the cached files while the MR and its pipeline are unchanged; --refresh forces a refetch.
#
# Usage: mr-snapshot.sh <repo-dir> <mr-iid> [--refresh]
# Output: one JSON summary; the files listed in "files" hold the full data.

source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

[[ $# -ge 2 ]] || die "usage: mr-snapshot.sh <repo-dir> <mr-iid> [--refresh]"
repo_dir="$1" iid="$2" refresh=false
[[ "${3:-}" == "--refresh" ]] && refresh=true
require_number "MR IID" "$iid"

require_glab
resolve_repo "$repo_dir"
dir="$(cache_root)/mr-$iid"
mkdir -p "$dir"

gl_api_to_file "merge_requests/$iid" "$dir/mr.next.json"
state_key() { jq -r '[.updated_at, .sha, (.head_pipeline.id // ""), (.head_pipeline.status // "")] | join("|")' "$1"; }
if ! $refresh && [[ -f "$dir/mr.json" && -f "$dir/discussions.json" && -f "$dir/jobs.json" ]] &&
    [[ "$(state_key "$dir/mr.json")" == "$(state_key "$dir/mr.next.json")" ]]; then
    reused=true
    rm "$dir/mr.next.json"
else
    reused=false
    mv "$dir/mr.next.json" "$dir/mr.json"
    gl_api_to_file "merge_requests/$iid/discussions?per_page=100" "$dir/discussions.json" --paginate
    pipeline_id="$(jq -r '.head_pipeline.id // empty' "$dir/mr.json")"
    if [[ -n "$pipeline_id" ]]; then
        gl_api_to_file "pipelines/$pipeline_id/jobs?per_page=100&include_retried=false" "$dir/jobs.json" --paginate
    else
        echo '[]' >"$dir/jobs.json"
    fi
fi

# Unresolved threads plus standalone human notes, in the shape used by get-mr-comments.
jq '
  def human_notes: [.notes[]? | select(.system == false) | {
    note_id: (.id | tostring), author: .author.username,
    resolvable: (.resolvable // false), resolved: (.resolved // false), body}];
  def location: ([.notes[]? | select(.system == false)
      | {path: (.position.new_path // .position.old_path // null), line: (.position.new_line // .position.old_line // null)}
      | select(.path != null or .line != null)] | first) // {path: null, line: null};
  {
    unresolved_discussions: [.[] | select(.individual_note == false)
      | select(any(.notes[]?; .system == false and (.resolvable // false) and ((.resolved // false) == false)))
      | location as $l | {discussion_id: .id, path: $l.path, line: $l.line, notes: human_notes}],
    resolved_discussions: [.[] | select(.individual_note == false)
      | select(any(.notes[]?; .system == false and (.resolvable // false)))
      | select(all(.notes[]? | select(.resolvable // false); .resolved // false))
      | location as $l | {discussion_id: .id, path: $l.path, line: $l.line, notes: human_notes}],
    non_threaded_notes: [.[] | select(.individual_note == true) | . as $d | .notes[]? | select(.system == false)
      | {discussion_id: $d.id, note_id: (.id | tostring), author: .author.username, body}]
  }' "$dir/discussions.json" >"$dir/review.json"

jq -n --arg dir "$dir" --argjson reused "$reused" \
    --slurpfile mr "$dir/mr.json" --slurpfile jobs "$dir/jobs.json" --slurpfile review "$dir/review.json" '
  $mr[0] as $m | $review[0] as $r | {
    mr: {iid: $m.iid, title: $m.title, state: $m.state, draft: $m.draft, web_url: $m.web_url,
         source_branch: $m.source_branch, target_branch: $m.target_branch, sha: $m.sha,
         merge_status: ($m.detailed_merge_status // $m.merge_status)},
    pipeline: (if $m.head_pipeline then {id: $m.head_pipeline.id, status: $m.head_pipeline.status, web_url: $m.head_pipeline.web_url} else null end),
    failed_jobs: [$jobs[0][] | select(.status == "failed") | {id, name, stage, allow_failure, web_url}],
    unfinished_jobs: [$jobs[0][] | select(.status | IN("created", "pending", "running", "waiting_for_resource", "preparing")) | {id, name, status}] | length,
    unresolved_discussions: ($r.unresolved_discussions | length),
    non_threaded_notes: ($r.non_threaded_notes | length),
    reused_cache: $reused,
    files: {mr: "\($dir)/mr.json", discussions: "\($dir)/discussions.json", review: "\($dir)/review.json", jobs: "\($dir)/jobs.json"}
  }'
