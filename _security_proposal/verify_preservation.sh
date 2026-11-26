#!/usr/bin/env bash
# verify_preservation.sh — capture or verify baseline. Never mutates existing files.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE="$REPO/_security_proposal/baseline"
mkdir -p "$BASE"

EXCLUDES=(
  -path "$REPO/_security_proposal" -prune -o
  -path "$REPO/venv" -prune -o
  -path "$REPO/.git" -prune -o
  -path "*/node_modules" -prune -o
  -path "*/.next" -prune -o
  -path "*/.next.*" -prune -o
  -path "*/__pycache__" -prune -o
  -path "*/.pytest_cache" -prune -o
  -name "*.pyc" -prune -o
  -name "tsconfig.tsbuildinfo" -prune -o
  -name "test-results" -prune -o
)

hash_tree() {
  cd "$REPO"
  find . "${EXCLUDES[@]}" -type f -print0 2>/dev/null \
    | sort -z | xargs -0 sha256sum 2>/dev/null | sort -k2
}

case "${1:-}" in
  baseline)
    ( cd "$REPO" && git status --short 2>&1 || true ) > "$BASE/git_status.txt"
    ( cd "$REPO" && git branch --show-current 2>&1 || true ) > "$BASE/git_branch.txt"
    ( cd "$REPO" && git log -1 --oneline 2>&1 || true ) > "$BASE/git_head.txt"
    hash_tree > "$BASE/hashes.sha256"
    echo "✅ Baseline captured: $(wc -l < "$BASE/hashes.sha256") files hashed"
    ;;
  verify)
    hash_tree > "$BASE/hashes_after.sha256"
    ( cd "$REPO" && git status --short 2>&1 || true ) > "$BASE/git_status_after.txt"
    FAIL=0

    if diff -q "$BASE/hashes.sha256" "$BASE/hashes_after.sha256" >/dev/null; then
      echo "✅ File hashes unchanged"
    else
      echo "❌ File hash differences:"
      diff "$BASE/hashes.sha256" "$BASE/hashes_after.sha256" | head -50
      FAIL=1
    fi

    base_git=$(grep -v '_security_proposal' "$BASE/git_status.txt" || true)
    curr_git=$(grep -v '_security_proposal' "$BASE/git_status_after.txt" || true)
    if [ "$base_git" = "$curr_git" ]; then
      echo "✅ Git status unchanged outside _security_proposal/"
    else
      echo "❌ Git status changed outside proposal:"
      diff <(echo "$base_git") <(echo "$curr_git") || true
      FAIL=1
    fi

    [ "$FAIL" -eq 0 ] && echo "✅ PRESERVATION VERIFIED" || { echo "🚨 VIOLATION"; exit 1; }
    ;;
  *) echo "Usage: $0 [baseline|verify]"; exit 2;;
esac
