#!/usr/bin/env bash
# Reply inside one MR discussion thread, optionally resolve it, then print the verified discussion.
#
# Usage: mr-reply.sh <repo-dir> <mr-iid> <discussion-id> <body-file> [--resolve]
# The body is read from a file so Markdown, quotes and backticks need no shell escaping.

source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

[[ $# -ge 4 ]] || die "usage: mr-reply.sh <repo-dir> <mr-iid> <discussion-id> <body-file> [--resolve]"
repo_dir="$1" iid="$2" discussion_id="$3" body_file="$4" resolve=false
[[ "${5:-}" == "--resolve" ]] && resolve=true
require_number "MR IID" "$iid"
[[ "$discussion_id" =~ ^[0-9a-f]{40}$ ]] ||
    die "discussion ID must be the 40-character hex id from mr-snapshot.sh, not a note ID: '$discussion_id'"
[[ -s "$body_file" ]] || die "body file is missing or empty: $body_file"

require_glab
resolve_repo "$repo_dir"
endpoint="merge_requests/$iid/discussions/$discussion_id"
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT

gl_api_to_file "$endpoint" "$tmp"
if $resolve; then
    jq -e '.individual_note == false and any(.notes[]; .resolvable)' "$tmp" >/dev/null ||
        die "discussion $discussion_id is not resolvable; reply without --resolve"
fi

gl_api "$endpoint/notes" --method POST --raw-field "body=$(cat "$body_file")" >"$tmp" ||
    die "posting the reply failed: $(jq -r '.message // empty' "$tmp" 2>/dev/null)"
note_id="$(jq -r '.id' "$tmp")"

if $resolve; then
    gl_api "$endpoint" --method PUT --field resolved=true >/dev/null || die "reply $note_id posted, but resolving failed"
fi

gl_api_to_file "$endpoint" "$tmp"
jq --arg note "$note_id" '{
  discussion_id: .id,
  reply_note_id: ($note | tonumber),
  reply_present: any(.notes[]; (.id | tostring) == $note),
  resolved: ([.notes[] | select(.resolvable) | .resolved] | if length == 0 then null else all end)
}' "$tmp"
