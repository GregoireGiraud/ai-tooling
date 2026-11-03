#!/usr/bin/env bash
# Repository-local Compose environment adapter, called by worktree-env-* targets.
set -euo pipefail

fail() { printf 'worktree-compose: %s\n' "$*" >&2; exit 1; }
main="$(pwd -P)"
[ -n "${WT_DEST:-}" ] && [ -n "${WT_ID:-}" ] || fail "WT_DEST et WT_ID sont requis."
dest="$(cd "$WT_DEST" && pwd -P)" || fail "Worktree introuvable."
[ "$dest" != "$main" ] && [ -f "$dest/.git" ] || fail "La destination doit être un worktree lié, distinct du principal."
[ "$(git -C "$main" rev-parse --path-format=absolute --git-common-dir)" = "$(git -C "$dest" rev-parse --path-format=absolute --git-common-dir)" ] || fail "La destination appartient à un autre dépôt."
[[ "$WT_ID" =~ ^wt-[a-z0-9_-]+-[a-f0-9]{12}$ ]] || fail "Identité d'environnement invalide."
base="${WT_COMPOSE_BASE:-compose.yaml}"
overlay="${WT_COMPOSE_OVERLAY:-compose.worktree.yaml}"
validator="$(dirname "${BASH_SOURCE[0]}")/worktree-compose-check.py"
compose=(docker compose --project-directory "$dest" -f "$dest/$base" -f "$dest/$overlay")
# Resolve this repository-owned service list without evaluating shell code.
read -r -a services <<<"${WT_SERVICES:-app db}"

validate() {
    "${compose[@]}" config --format json | python3 "$validator" "$dest" "$WT_ID" "${services[@]}"
}

case "${1:-}" in
    bootstrap)
        for item in ${WT_COPY:-}; do
            if [ -e "$main/$item" ] && [ ! -e "$dest/$item" ]; then
                mkdir -p "$(dirname "$dest/$item")"
                cp -a --reflink=auto "$main/$item" "$dest/$item"
            fi
        done
        # Render atomically; the public target invalidates its marker before this call.
        python3 - "$main/compose.worktree.tpl.yaml" "$dest/$overlay" "$WT_ID" <<'PY'
from pathlib import Path
import sys
import tempfile

source, target, project = sys.argv[1:]
content = Path(source).read_text().replace("__PROJECT__", project)
with tempfile.NamedTemporaryFile(mode="w", dir=Path(target).parent, delete=False) as stream:
    stream.write(content)
    temporary = Path(stream.name)
temporary.replace(target)
PY
        validate
        ;;
    up)
        validate
        diff -rq "$main/docker" "$dest/docker" >/dev/null || fail "docker/ diffère ; préparer les images depuis le principal."
        "${compose[@]}" up -d --no-build --wait "${services[@]}"
        # Poll DB readiness even when the repository has no Compose healthcheck.
        ready=0
        for ((attempt=0; attempt<30; attempt++)); do
            if "${compose[@]}" exec -T "${WT_DB_SERVICE:-db}" pg_isready -q; then ready=1; break; fi
            sleep 1
        done
        [ "$ready" = 1 ] || fail "La base de test ne devient pas disponible."
        make -C "$dest" --no-print-directory "${WT_TEST_DB_TARGET:-migrate-test}"
        ;;
    down) validate; "${compose[@]}" down ;;
    rm) validate; "${compose[@]}" down --volumes --remove-orphans ;;
    *) fail "Opération attendue : bootstrap, up, down ou rm." ;;
esac
