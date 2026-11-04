#!/usr/bin/env bash
# Repository-local Compose environment adapter, called by the worktree-env-* targets from the main clone.
set -euo pipefail

fail() { printf 'worktree-compose: %s\n' "$*" >&2; exit 1; }
main="$(pwd -P)"
[ -n "${WT_DEST:-}" ] && [ -n "${WT_ID:-}" ] || fail "WT_DEST and WT_ID are set by the worktree-* targets."
dest="$(cd "$WT_DEST" && pwd -P)" || fail "worktree not found: $WT_DEST"
[ "$dest" != "$main" ] && [ -f "$dest/.git" ] || fail "the destination must be a linked worktree, distinct from the main clone."
[ "$(git -C "$main" rev-parse --path-format=absolute --git-common-dir)" = "$(git -C "$dest" rev-parse --path-format=absolute --git-common-dir)" ] || fail "the destination belongs to another repository."
[[ "$WT_ID" =~ ^wt-[a-z0-9_-]+-[a-f0-9]{12}$ ]] || fail "invalid environment identity: $WT_ID"

dir="${WT_COMPOSE_DIR:-.}"
dir="${dir%/}"
[[ "$dir" != /* && "/$dir/" != */../* ]] || fail "WT_COMPOSE_DIR must stay inside the repository: $dir"
src="$main/$dir"
dst="$dest/$dir"
[ -d "$dst" ] || fail "missing component folder in the worktree: $dir"
# One Compose project per component keeps --remove-orphans from crossing components.
project="$WT_ID"
[ "$dir" = "." ] || project="$WT_ID-$(printf '%s' "${dir##*/}" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9_-' '-')"
base="${WT_COMPOSE_BASE:-compose.yaml}"
overlay="${WT_COMPOSE_OVERLAY:-compose.override.yaml}"
validator="$(dirname "${BASH_SOURCE[0]}")/worktree-compose-check.py"
compose=(docker compose --project-directory "$dst" -f "$dst/$base" -f "$dst/$overlay")
# Resolve this repository-owned service list without evaluating shell code.
read -r -a services <<<"${WT_SERVICES:-app db}"
db_service="${WT_DB_SERVICE-db}"
db_target="${WT_TEST_DB_TARGET-migrate-test}"

validate() {
    "${compose[@]}" config --format json | python3 "$validator" "$dest" "$project" "${services[@]}"
}

# Images are reused with --no-build: their tracked build contexts must match the main clone.
# Ignored files (certificates, shell history, runtime volumes) never count.
check_image_contexts() {
    local context path
    for context in ${WT_IMAGE_CONTEXTS-docker}; do
        path="$dir/$context"
        path="${path#./}"
        [ "$(git -C "$main" rev-parse -q --verify "HEAD:$path" 2>/dev/null)" = "$(git -C "$dest" rev-parse -q --verify "HEAD:$path" 2>/dev/null)" ] ||
            fail "$path differs from the main clone's commit: build the images from the main clone first."
        [ -z "$(git -C "$main" status --porcelain -- "$path")" ] && [ -z "$(git -C "$dest" status --porcelain -- "$path")" ] ||
            fail "$path has local changes in the main clone or the worktree: images cannot be trusted for --no-build."
    done
}

case "${1:-}" in
    bootstrap)
        # The rendered overlay replaces any compose.override.yaml of the worktree: never a tracked
        # one, and never a file that could be committed by mistake.
        path="$dir/$overlay"
        path="${path#./}"
        ! git -C "$dest" ls-files --error-unmatch -- "$path" >/dev/null 2>&1 ||
            fail "$path is tracked: set WT_COMPOSE_OVERLAY to another file name (see compose-isolation.md)."
        git -C "$dest" check-ignore -q -- "$path" || fail "$path is not git-ignored: ignore it before bootstrapping."
        for item in ${WT_COPY:-}; do
            if [ -e "$src/$item" ] && [ ! -e "$dst/$item" ]; then
                mkdir -p "$(dirname "$dst/$item")"
                cp -a --reflink=auto "$src/$item" "$dst/$item"
            fi
        done
        # Render atomically; the public target invalidates its marker before this call.
        python3 - "$src/compose.worktree.tpl.yaml" "$dst/$overlay" "$project" "$main" <<'PY'
from pathlib import Path
import sys
import tempfile

source, target, project, main = sys.argv[1:]
content = Path(source).read_text().replace("__PROJECT__", project).replace("__MAIN__", main)
with tempfile.NamedTemporaryFile(mode="w", dir=Path(target).parent, delete=False) as stream:
    stream.write(content)
    temporary = Path(stream.name)
temporary.replace(target)
PY
        validate
        ;;
    up)
        validate
        check_image_contexts
        "${compose[@]}" up -d --no-build --wait "${services[@]}"
        if [ -n "$db_service" ]; then
            # Poll readiness even when the repository has no Compose healthcheck.
            ready=0
            for ((attempt=0; attempt<30; attempt++)); do
                if "${compose[@]}" exec -T "$db_service" pg_isready -q; then ready=1; break; fi
                sleep 1
            done
            [ "$ready" = 1 ] || fail "the test database did not become ready."
        fi
        [ -z "$db_target" ] || make -C "$dst" --no-print-directory "$db_target"
        ;;
    down) validate; "${compose[@]}" down ;;
    rm) validate; "${compose[@]}" down --volumes --remove-orphans ;;
    *) fail "expected operation: bootstrap, up, down or rm." ;;
esac
