#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

KIND="${1:?usage: publish.sh <news|metrics> [commit message]}"

case "$KIND" in
  news)
    FILE="index.html"
    DEFAULT_MSG="Daily WoW Forever news digest"
    ;;
  metrics)
    FILE="metrics.html"
    DEFAULT_MSG="Daily WoW Forever metrics refresh"
    ;;
  *)
    echo "unknown publish kind: $KIND" >&2
    exit 2
    ;;
esac

MSG="${2:-${DEFAULT_MSG} $(date '+%Y-%m-%d %H:%M %Z')}"

if [ ! -f "$FILE" ]; then
  echo "missing $FILE" >&2
  exit 1
fi

git add "$FILE"

if git diff --cached --quiet; then
  echo "No changes in $FILE; nothing to publish."
  exit 0
fi

git commit -m "$MSG"
git push origin main
echo "Published $FILE to origin/main."
