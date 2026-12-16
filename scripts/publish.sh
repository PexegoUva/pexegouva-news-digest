#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

KIND="${1:?usage: publish.sh <news|metrics|gw|all> [commit message]}"

case "$KIND" in
  news)
    FILES=(index.html)
    DEFAULT_MSG="Daily WoW Forever news digest"
    ;;
  metrics)
    FILES=(metrics.html data/bosses.js)
    DEFAULT_MSG="Daily WoW Forever metrics refresh"
    ;;
  gw)
    FILES=(games-workshop.html)
    DEFAULT_MSG="Daily Games Workshop digest"
    ;;
  all)
    FILES=(index.html metrics.html games-workshop.html data/bosses.js)
    DEFAULT_MSG="Daily digest refresh"
    ;;
  *)
    echo "unknown publish kind: $KIND" >&2
    exit 2
    ;;
esac

MSG="${2:-${DEFAULT_MSG} $(date '+%Y-%m-%d %H:%M %Z')}"
BRANCH="update/${KIND}-$(date +%Y%m%d-%H%M%S)"

for file in "${FILES[@]}"; do
  if [ ! -f "$file" ]; then
    echo "missing $file" >&2
    exit 1
  fi
done

if [ "$(git rev-parse --abbrev-ref HEAD)" != "main" ]; then
  echo "publish.sh must run from main. Current branch: $(git rev-parse --abbrev-ref HEAD)" >&2
  exit 1
fi

git add "${FILES[@]}"

if git diff --cached --quiet; then
  echo "No changes in ${FILES[*]}; nothing to publish."
  exit 0
fi

git checkout -B "$BRANCH"
git commit -m "$MSG"
git push -u origin "$BRANCH"
echo "Pushed $BRANCH. GitHub Actions will open and merge the PR."
