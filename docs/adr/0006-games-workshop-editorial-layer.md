# ADR 0006: Games Workshop editorial layer: embedded videos and official game logos

- **Status:** Accepted
- **Date:** 2026-12-18
- **Decision owner:** PexegoUva
- **Related:** ADR 0001, ADR 0005, `templates/games-workshop.html`, `assets/games-workshop.js`, `content/games-workshop.html`

## Context

The World News, World of Warcraft and Videogames sections adopted the shared editorial layer and real imagery while the Games Workshop page kept its older presentation: a plain bullet TL;DR, `p.small.muted` source lines, link-only video cards without thumbnails, no game logos and no update/trust chrome. The daily Games Workshop automation rewrites `content/games-workshop.html`, so any presentation improvement placed only in that file would be lost on the next run.

## Decision

1. Bring `content/games-workshop.html` onto the shared editorial components:
   - summary header and `.tl-grid` / `.tl-card` tiles instead of a plain list,
   - an `.update-banner` after the summary,
   - `.card-kicker`, `.fact-chips`, `.source-row` chips, shared `.stat-tile` snapshot tiles and a `.takeaway-grid` deep summary,
   - a `.trust-strip` at the top of `#gw-sources`.
2. Replace the old link-only `a.video-card` videos with the shared click-to-play facade under `#gw-videos`:
   - `<h3 id="gw-videos" class="subhead">` is required because the template sidebar links to `#gw-videos`,
   - each card uses `.media-embed` / `.media-frame` / `a.media-play[data-media-embed]` with the `i.ytimg.com` thumbnail, `.media-meta` and `.video-body` (`video-title` / `video-why`),
   - no direct-link `.video-card` anchors.
3. Add the four official game logos to `assets/gw/` (`warhammer-40000.svg`, `warhammer-age-of-sigmar.svg`, `warhammer-the-old-world.svg`, `blood-bowl.svg`) and inject them into the four `.game-head` sections from `assets/games-workshop.js`, keyed by `#gw-40k`, `#gw-aos`, `#gw-old-world`, `#gw-blood-bowl`. The template owns the logos and styling; content does not carry `.game-logo` markup.
4. Extend `scripts/build.py` to reject a missing `#gw-videos`, direct-link `.video-card` anchors, video cards without `data-media-embed`, and embedded IDs without an `i.ytimg.com` thumbnail.
5. Update the scheduled `Daily Games Workshop news digest` prompt to require the shared components and embedded video facade, and to preserve the game heading IDs and template-injected logos.
6. Stage the new logo assets in `scripts/publish.sh gw` and `all`, and precache them in `sw.js` with a bumped cache version.

## Consequences

- Daily Games Workshop runs keep the visual-first presentation, thumbnail embeds and game logos instead of reverting to the older layout.
- A regression fails the build before publishing.
- The page-specific script now owns logo injection as well as the battlefield guides and Wahapedia tooltips.
- New game sections must keep the four existing h2 IDs; adding another game needs a logo asset and a mapping entry in `assets/games-workshop.js`.
