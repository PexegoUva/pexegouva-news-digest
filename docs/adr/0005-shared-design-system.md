# ADR 0005: Shared design system and editorial component layer

- **Status:** Accepted
- **Date:** 2026-12-18
- **Decision owner:** PexegoUva
- **Related:** ADR 0001

## Context

Every page (five generated sections plus `home.html`) carried its own copy of the same ~500 lines of base CSS and ~230 lines of shell JavaScript (sidebar drawer, progress bar, scroll-to-top, TOC highlighting, filter bar, click-to-play media, service worker). The copies had already drifted: `index.html` had video action-bar CSS that the other pages lacked, `metrics.html` differed on spacing rules, and editorial cards were purely text blocks even when real thumbnails, stats or media were already available in the DOM.

The design goal is a visual news hub: scan what matters first, see sources and time context clearly, keep long text available without letting it dominate, and never invent imagery or data.

## Decision

1. Move the shared frontend into two assets owned by the main branch:
   - `assets/site.css` — tokens, base, layout/sidebar, hero, cards, TL;DR tiles, media facades, charts/stats, top-story grid, timeline, trust chips, responsive rules, print and reduced-motion.
   - `assets/site.js` — shell behaviours, filter, TOC, click-to-play media (unless `<body data-media-actions="on">` for the WoW action-bar variant), editorial card enhancements and PWA registration.
2. Templates link `assets/site.css` and defer `assets/site.js`; each keeps only page-specific CSS (Games Workshop playbooks/Wahapedia/battlefield guides, WoW spec/ilvl/timing blocks, Metrics raid/boss modal, Videogames MMO board). Page-specific scripts are extracted to `assets/wow-media.js` (WoW video action bar), `assets/metrics.js` (raid tabs + boss modal) and `assets/games-workshop.js` (battlefield renderer + Wahapedia tooltips), cached by the service worker.
3. `home.html` keeps only its live dashboard CSS and feed renderer. It extracts real thumbnails from the fetched section cards (`.media-frame img`) and renders them in lead/compact story cards.
4. `scripts/build.py` reads class names from `assets/site.css` as well as each template, so content automations can keep using shared classes; `scripts/publish.sh` stages both assets; `sw.js` precaches them with a bumped cache version and treats CSS as network-first.
5. Editorial enhancements are progressive and non-destructive: long body paragraphs are clamped with an accessible “Read more” toggle instead of being deleted, cards containing media get a `has-media` class, the first World News top story becomes the featured story with a horizontal media layout, and imageless top stories get a CSS rank watermark fallback. No fake images, stats or locations are generated.

## Consequences

- One place changes navigation, accessibility, card hierarchy, responsive rules and interaction for every page.
- Template diffs stay focused on page-specific presentation; automations still only touch `content/`.
- `build.py --check` still enforces the content/template class contract.
- `home.html` remains hand-maintained but no longer duplicates shell CSS/JS.
- Service worker cache version must be bumped whenever the shell is changed for returning PWA users; network-first CSS also reduces stale styles.
