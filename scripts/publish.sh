#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

KIND="${1:?usage: publish.sh <news|metrics> [commit message]}"

case "$KIND" in
  news)
    FILE="index.html"
    PREFIX="news"
    DEFAULT_MSG="Daily WoW Forever news digest"
    ;;
  metrics)
    FILE="metrics.html"
    PREFIX="metrics"
    DEFAULT_MSG="Hourly WoW Forever metrics refresh"
    ;;
  *)
    echo "unknown publish kind: $KIND" >&2
    exit 2
    ;;
esac

REPO="${GITHUB_REPO:-PexegoUva/wow-forever-digest}"
REMOTE="${GIT_REMOTE:-origin}"
BRANCH="update/${PREFIX}-$(date +%Y%m%d-%H%M%S)"
MSG="${2:-${DEFAULT_MSG} $(date '+%Y-%m-%d %H:%M %Z')}"

if [ ! -f "$FILE" ]; then
  echo "missing $FILE" >&2
  exit 1
fi

if git diff --quiet -- "$FILE" && [ -z "$(git status --porcelain -- "$FILE")" ]; then
  echo "No changes in $FILE; nothing to publish."
  exit 0
fi

git checkout -B "$BRANCH"
git add "$FILE"
git commit -m "$MSG"
git push -u "$REMOTE" "$BRANCH"

gh pr create \
  --repo "$REPO" \
  --base main \
  --head "$BRANCH" \
  --title "$MSG" \
  --body "Automated update to \`$FILE\`." >/dev/null

gh pr merge "$BRANCH" --repo "$REPO" --squash

git checkout main
git pull --ff-only "$REMOTE" main
git branch -D "$BRANCH" >/dev/null 2>&1 || true
git push "$REMOTE" --delete "$BRANCH" >/dev/null 2>&1 || true
echo "Published $FILE to $REPO main."
