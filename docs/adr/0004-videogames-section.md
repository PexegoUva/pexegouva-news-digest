# ADR 0004: Dedicated Videogames section for MMOs, Steam and fact-checking

- **Status:** Accepted
- **Date:** 2026-12-16
- **Decision owner:** PexegoUva
- **Related:** ADR 0001, ADR 0003

## Context

The World News section carried an MMO/videogames pulse, but its recurring general-news cadence and global scope did not fit a dedicated games desk. The owner wants a videogames section focused on MMOs, informed by live Steam public data (Steam Charts, launches, reviews), a curated watchlist of Warhammer 40,000 and ARPG titles, official news from [Return of Reckoning](https://returnofreckoning.com/en/news) (the free-to-play Warhammer Online: Age of Reckoning revival), and transcripts from the Spanish-language MMORPG channel [Nairril / Nai News](https://www.youtube.com/@nairril), with a stronger fake-news filter and a visual-first presentation that links to sources instead of long text. No Steam profile, username, library list, playtime or achievement data may be displayed or linked.

## Decision

Add a fifth generated page using the existing template/content split:

- `videogames.html` ← `templates/videogames.html` + `content/videogames.html` + `content/videogames.meta.json`.
- Move the MMO pulse and calendar from `content/world-news.html` into the new Videogames page; World News keeps its TL;DR, Top 5, investments, AI, software, global news, big picture and sources.
- `scripts/build.py` validates and builds `videogames.html`; `scripts/publish.sh games` publishes only its files and `all` includes it.
- Add the Videogames link to the sidebar and footer on every section and a Videogames feed/column on `home.html` reading `#mmo-pulse .game-card`.
- Add `videogames.html` to the service-worker app shell and bump its cache version.

### Content and verification rules

- Present Steam Charts numbers as a point-in-time snapshot, not total players or subscribers; state that Steam-only counts undercount standalone launchers and consoles.
- Pick coverage from a curated watchlist of Warhammer 40,000 and ARPG titles plus similar releases. Never publish a Steam profile link, username, playtime, achievements, library list or library stats on the page, and never phrase coverage as games the reader owns or plays.
- Track official Return of Reckoning news from `https://returnofreckoning.com/en/news` in the MMO pulse. Link patch notes, roadmaps and events to their official posts, and label Public Test Server (PTS) changes and roadmap plans `Pending` until they ship to the live server.
- Use [Nairril / Nai News](https://www.youtube.com/@nairril) as a creator source and analysis input: read the latest weekly video's transcript (Spanish auto-generated captions are acceptable), translate and paraphrase its roundup in the creator radar, and verify proper nouns, dates and claims against official studio, Steam or named reporting before labelling. Treat transcripts as leads, not confirmation; when a video conflicts with a primary source (for example Pirate Royalty's launch date), the primary source wins and the claim stays `Mixed` or `Pending`.
- Separate chart rank from quality: show review health beside concurrency and top-seller rank, with review counts and dates.
- Label claims `Confirmed`, `Pending` or `Mixed` in the fake-news filter; treat announced mergers and Early Access/beta dates as not shipped, and publisher exits as not closures.
- Prefer primary Steam/official-studio pages and named reporting (VGC, Variety, MassivelyOP, MMOHuts, MMORPG); exclude anonymous leaks, social-only claims, content farms and clickbait.
- Keep the page visual-first: stat tiles, bar comparisons, game cards, timelines, trust chips and source chips.

## Consequences

### Positive

- MMOs, Steam charts, launches and the curated watchlist have a stable home with the right cadence and navigation.
- World News stays focused on global news while the games desk keeps its own critical layer and sources.
- The home page surfaces Videogames alongside the other sections without new runtime dependencies.

### Negative / trade-offs

- Steam numbers and game news change quickly; the static page is a dated snapshot and needs re-capturing to stay current.
- Steam review scores are self-selected and can be affected by review bombing, so they are presented as one signal beside charts and official sources rather than a verdict.
