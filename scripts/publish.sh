#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

KIND="${1:?usage: publish.sh <news|metrics|wow|gw|world|games|all> [commit message]}"

case "$KIND" in
  news)
    FILES=(index.html content/index.html content/index.meta.json templates/index.html assets/site.css assets/site.js assets/wow-media.js)
    DEFAULT_MSG="Daily WoW Forever news digest"
    ;;
  metrics)
    FILES=(metrics.html data/bosses.js content/metrics.html content/metrics.meta.json templates/metrics.html assets/site.css assets/site.js assets/metrics.js)
    DEFAULT_MSG="Daily WoW Forever metrics refresh"
    ;;
  wow)
    FILES=(index.html metrics.html data/bosses.js content/index.html content/index.meta.json content/metrics.html content/metrics.meta.json templates/index.html templates/metrics.html assets/site.css assets/site.js assets/wow-media.js assets/metrics.js)
    DEFAULT_MSG="Daily WoW Forever digest"
    ;;
  gw)
    FILES=(games-workshop.html data/wahapedia.js content/games-workshop.html content/games-workshop.meta.json templates/games-workshop.html assets/site.css assets/site.js assets/games-workshop.js assets/gw/warhammer-40000.svg assets/gw/warhammer-age-of-sigmar.svg assets/gw/warhammer-the-old-world.svg assets/gw/blood-bowl.svg)
    DEFAULT_MSG="Daily Games Workshop digest"
    ;;
  world)
    FILES=(world-news.html content/world-news.html content/world-news.meta.json templates/world-news.html assets/site.css assets/site.js)
    DEFAULT_MSG="World news digest"
    ;;
  games)
    FILES=(videogames.html content/videogames.html content/videogames.meta.json templates/videogames.html assets/site.css assets/site.js)
    DEFAULT_MSG="Videogames digest"
    ;;
  all)
    FILES=(index.html metrics.html games-workshop.html world-news.html videogames.html data/bosses.js data/wahapedia.js content/index.html content/index.meta.json content/metrics.html content/metrics.meta.json content/games-workshop.html content/games-workshop.meta.json content/world-news.html content/world-news.meta.json content/videogames.html content/videogames.meta.json templates/index.html templates/metrics.html templates/games-workshop.html templates/world-news.html templates/videogames.html assets/site.css assets/site.js assets/wow-media.js assets/metrics.js assets/games-workshop.js assets/gw/warhammer-40000.svg assets/gw/warhammer-age-of-sigmar.svg assets/gw/warhammer-the-old-world.svg assets/gw/blood-bowl.svg)
    DEFAULT_MSG="Daily digest refresh"
    ;;
  *)
    echo "unknown publish kind: $KIND" >&2
    exit 2
    ;;
esac

python3 scripts/build.py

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
