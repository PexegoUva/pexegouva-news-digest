#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

KIND="${1:?usage: publish.sh <news|metrics|wow|gw|world|games|site|all> [commit message]}"

case "$KIND" in
  news)
    FILES=(index.html content/index.json)
    DEFAULT_MSG="Daily WoW Forever news digest"
    ;;
  metrics)
    FILES=(metrics.html content/metrics.json data/bosses.js assets/bosses)
    DEFAULT_MSG="Daily WoW Forever metrics refresh"
    ;;
  wow)
    FILES=(index.html metrics.html content/index.json content/metrics.json data/bosses.js assets/bosses)
    DEFAULT_MSG="Daily WoW Forever digest"
    ;;
  gw)
    FILES=(games-workshop.html content/games-workshop.json data/wahapedia.js)
    DEFAULT_MSG="Daily Games Workshop digest"
    ;;
  world)
    FILES=(world-news.html content/world-news.json)
    DEFAULT_MSG="World news digest"
    ;;
  games)
    FILES=(videogames.html content/videogames.json)
    DEFAULT_MSG="Videogames digest"
    ;;
  site)
    FILES=(home.html sw.js manifest.json icons/pexegouva-app-192.png icons/pexegouva-app-512.png scripts/build.py scripts/render.py scripts/publish.sh scripts/sync-boss-details.py templates/index.html templates/metrics.html templates/games-workshop.html templates/world-news.html templates/videogames.html assets/site.css assets/site.js assets/videogames.js assets/pexegouva-logo.svg assets/pexegouva-favicon.svg assets/pexegouva-p.svg assets/pexegouva-app-icon.svg assets/wow-media.js assets/metrics.js assets/games-workshop.js assets/gw/warhammer-40000.svg assets/gw/warhammer-age-of-sigmar.svg assets/gw/warhammer-the-old-world.svg assets/gw/blood-bowl.svg assets/bosses index.html metrics.html games-workshop.html world-news.html videogames.html README.md docs/CONTENT-SCHEMA.md automations/wow-forever.md automations/games-workshop.md automations/world-news.md automations/videogames.md)
    DEFAULT_MSG="Update site presentation"
    ;;
  all)
    FILES=(index.html metrics.html games-workshop.html world-news.html videogames.html data/bosses.js data/wahapedia.js content/index.json content/metrics.json content/games-workshop.json content/world-news.json content/videogames.json templates/index.html templates/metrics.html templates/games-workshop.html templates/world-news.html templates/videogames.html assets/site.css assets/site.js assets/videogames.js assets/pexegouva-logo.svg assets/pexegouva-favicon.svg assets/pexegouva-p.svg assets/pexegouva-app-icon.svg assets/wow-media.js assets/metrics.js assets/games-workshop.js assets/gw/warhammer-40000.svg assets/gw/warhammer-age-of-sigmar.svg assets/gw/warhammer-the-old-world.svg assets/gw/blood-bowl.svg assets/bosses home.html sw.js manifest.json icons/pexegouva-app-192.png icons/pexegouva-app-512.png scripts/build.py scripts/render.py scripts/publish.sh scripts/sync-boss-details.py README.md docs/CONTENT-SCHEMA.md automations/wow-forever.md automations/games-workshop.md automations/world-news.md automations/videogames.md)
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
  if [ ! -e "$file" ]; then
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
