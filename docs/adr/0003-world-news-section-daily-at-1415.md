# ADR 0003: World News section refreshed daily at 14:15

- **Status:** Accepted
- **Date:** 2026-12-16
- **Decision owner:** PexegoUva
- **Related:** ADR 0001, ADR 0002

## Context

The site covered two domains — WoW: Forever and Games Workshop — with daily digests. The next section needs to cover general world news: Top 5 world stories, investments, AI & LLMs, software development, global-shaping news and cybersecurity/data breaches. The cybersecurity section (`#cybersecurity`) is anchored on the Spanish public breach registry [brechas.es](https://brechas.es/) and supplemented by the AEPD, INCIBE, CCN-CERT, CISA, SecurityWeek, BleepingComputer, The Hacker News, The Record, SANS NewsBites and KrebsOnSecurity. General news carries a higher risk of fake news, clickbait and duplicated or unverified claims than the existing game-focused sources, and benefits from a predictable daily refresh. The section is visual-first: compact tiles, stat cards, status badges and source chips so readers can scan a story and click through to the original source instead of reading long blocks of text.

## Decision

Add a fourth generated page using the same template/content split and publishing pipeline:

- `world-news.html` ← `templates/world-news.html` + `content/world-news.html` + `content/world-news.meta.json`.
- `scripts/build.py` validates and builds it exactly like the other pages.
- `scripts/publish.sh world` publishes only the World News files; `all` includes them.
- `home.html` reads the Top 5 from `#world-top .card` in `world-news.html`.
- A dedicated automation, `World news digest — daily at 14:15`, replaces only the two `content/world-news.*` files every day at 14:15 CET, validates with `scripts/build.py` and publishes via `scripts/publish.sh world`.
- The template sidebar links to `#cybersecurity`, so the World News content and automation prompt must always include the dedicated Cybersecurity & Data Breaches section, sourced primarily from `brechas.es` plus official and specialist breach/security reporting.

### Verification and labelling rules

- Prefer primary sources and established newsrooms with editorial standards; require two independent sources for significant contested facts.
- Exclude rumours, anonymous leaks, social-only claims, content farms, AI-generated slop, clickbait and speculation presented as fact.
- Label verified reporting (`verified-card`), analysis/opinion (`analysis-card`) and older context (`context-card`) distinctly.
- Record publication dates and capture times for market data; never invent prices, quotes or links.
- Keep five Top 5 cards in `#world-top` with `h4`, `.source-date`, a non-small paragraph and `.source-row` source links so the home page can scrape them; wrap them in `.top5-grid` / `.top-story` with `.rank-badge` and `.fact-chips`.
- Present each section with visual dashboard components from `templates/world-news.html`: `tl-grid`/`tl-card` for TL;DR, `stat-grid`/`stat-tile` for numbers, `impact-row`/`impact-chip` for quick signals, `tile-list` for breakouts, `takeaway-grid` for the big picture and `source-row` chips linking to original reporting.
- Embed verified video inline inside the matching story card of the relevant existing section using `media-embed`/`media-frame`/`media-play`/`media-meta`, with no dedicated videos section: use a click-to-play YouTube facade that swaps to a privacy-enhanced `youtube-nocookie.com` iframe with the native YouTube player controls (play/pause, volume, captions, settings, fullscreen, Watch on YouTube), or a direct HTML5 `<video>` source from the publisher when a stable public source exists, always with source links and metadata.

## Consequences

### Positive

- General news runs on a predictable daily 14:15 CET cadence without changing the design shell or shared navigation.
- Verification rules are visible both in the page and in the automation prompt.
- The home page includes World News with no new runtime dependencies.

### Negative / trade-offs

- Verification is model-driven and depends on the quality and accessibility of sources at run time; the page shows sources and capture dates so readers can check claims.
- Daily runs share the 14:00–14:30 CET slot with the WoW and Games Workshop digests; the automation is instructed to prefer fewer verified stories over padding.
